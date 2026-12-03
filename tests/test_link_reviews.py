"""Navigation optimization may never smuggle a prose/metadata change past review."""
import copy
import unittest

from automation.link_reviews import classify_link_only_changes, review_link_only_changes


def page(body, title='Old', updated='2026-12-01', extra=''):
    return '---\ntitle: '+title+'\ntype: 概念\nupdated: '+updated+'\n'+extra+'---\n\n'+body+'\n'


def entity(pid, name, path=None, aliases=None):
    return {'id': pid, 'canonical_name': name, 'aliases': aliases or [], 'type': '概念',
            'markdown_path': path or 'concepts/'+pid+'.md', 'html_path': pid+'.html'}


class LinkReviewTests(unittest.TestCase):
    def setUp(self):
        self.old = entity('Cold', 'Old')
        self.target = entity('Ctarget', 'Target', aliases=['Alias'])
        self.other = entity('Cother', 'Other')
        self.path = self.old['markdown_path']
        self.reg = {'entities': [self.old, self.target, self.other]}
        self.pages = {self.path: page('A Target mechanism.'),
                      self.target['markdown_path']: page('Target means a specific mechanism.', 'Target'),
                      self.other['markdown_path']: page('A different concept.', 'Other')}
        self.calls = []

    def classify(self, before=None, after=None, before_reg=None, after_reg=None, **kw):
        return classify_link_only_changes(before or self.pages, before_reg or self.reg,
                                           after or self.pages, after_reg or self.reg, **kw)

    def proposed(self, body='A [[Target]] mechanism.'):
        return dict(self.pages, **{self.path: page(body, updated='2026-12-03')})

    def stage(self, verdict='supported', reason='Context and target define the same mechanism.'):
        def run(name, schema, instruction, payload, web=False):
            self.calls.append((name, schema, instruction, copy.deepcopy(payload), web))
            return {'decisions': [{'id': link['id'], 'verdict': verdict, 'reason': reason}
                                  for link in payload['links']], 'review': []}
        return run

    def review(self, c, pages=None, reg=None, verdict='supported'):
        return review_link_only_changes(c, pages or self.proposed(), reg or self.reg, self.stage(verdict))

    def test_new_wrapper_only_classified_and_supported_retained(self):
        after = self.proposed()
        old_copy, new_copy = copy.deepcopy(self.pages), copy.deepcopy(after)
        c = self.classify(after=after)
        self.assertEqual(set(c['link_pages']), {self.path})
        self.assertEqual(c['link_changes'][0]['kind'], 'new_wrapper')
        r = self.review(c, after)
        self.assertEqual(r['link_pages'][self.path], after[self.path])
        self.assertEqual(self.pages, old_copy)
        self.assertEqual(after, new_copy)
        self.assertEqual(self.calls[0][0], 'independent-linkcheck')
        self.assertFalse(self.calls[0][4])
        self.assertEqual(set(self.calls[0][3]), {'review_scope', 'old_facts_rechecked', 'links', 'targets'})
        self.assertFalse(r['link_report']['old_facts_rechecked'])
        self.assertNotIn('style', r['audit'])
        self.assertTrue(r['proofs'][self.path]['final_character_equal'])
        self.assertNotIn('before_text', r['proofs'][self.path])

    def test_number_or_prose_change_requires_full_review(self):
        for body in ('A [[Target]] mechanism with 2 steps.', 'A new [[Target]] mechanism.',
                     'A [[Target]] mechanism.\n\nA real new application.'):
            c = self.classify(after=self.proposed(body))
            self.assertNotIn(self.path, c['link_pages'])
            self.assertIn('visible body changed', c['excluded'][self.path])

    def test_whitespace_unicode_and_case_are_not_normalized(self):
        before = dict(self.pages, **{self.path: page('A é Target.')})
        for body in ('A é [[Target]].', 'A é  [[Target]].', 'a é [[Target]].'):
            c = self.classify(before=before, after=self.proposed(body))
            self.assertNotIn(self.path, c['link_pages'])

    def test_aliased_label_equal_visible_body_is_allowed(self):
        c = self.classify(after=self.proposed('A [[Alias|Target]] mechanism.'))
        self.assertEqual(c['link_changes'][0]['new_binding']['id'], self.target['id'])
        r = self.review(c, self.proposed('A [[Alias|Target]] mechanism.'), verdict='error')
        self.assertIn('A Target mechanism.', r['link_pages'][self.path])
        self.assertNotIn('[[Alias', r['link_pages'][self.path])
        self.assertEqual(r['link_report']['raw_audit']['decisions'][0]['verdict'], 'error')

    def test_label_never_changed_to_target_name_on_unwrap(self):
        c = self.classify(after=self.proposed('A [[Other|Target]] mechanism.'))
        r = self.review(c, self.proposed('A [[Other|Target]] mechanism.'), verdict='unverified')
        self.assertIn('A Target mechanism.', r['link_pages'][self.path])

    def test_metadata_changes_rejected(self):
        for extra in ('field: changed\n', 'infobox:\n  count: 2\n', 'created: 2026-12-02\n'):
            after = self.proposed()
            after[self.path] = page('A [[Target]] mechanism.', extra=extra)
            self.assertNotIn(self.path, self.classify(after=after)['link_pages'])
        before = dict(self.pages, **{self.path: page('A Target mechanism.', extra='value: true\n')})
        after = dict(self.proposed(), **{self.path: page('A [[Target]] mechanism.', extra='value: 1\n')})
        self.assertNotIn(self.path, self.classify(before=before, after=after)['link_pages'])

    def test_only_valid_timestamp_updated_exception(self):
        after = self.proposed()
        after[self.path] = page('A [[Target]] mechanism.', updated='"2026-12-03T14:25:01Z"')
        self.assertIn(self.path, self.classify(after=after)['link_pages'])
        for updated in ('not-a-date', '{extra: true}', '2026-99-99', '123'):
            after[self.path] = page('A [[Target]] mechanism.', updated=updated)
            self.assertNotIn(self.path, self.classify(after=after)['link_pages'])

    def test_duplicate_yaml_keys_and_new_primary_excluded(self):
        after = self.proposed()
        after[self.path] = page('A [[Target]] mechanism.', extra='title: Old\n')
        self.assertNotIn(self.path, self.classify(after=after)['link_pages'])
        self.assertNotIn(self.path, self.classify(after=self.proposed(), primary_path=self.path)['link_pages'])
        new_path = 'concepts/Cnew.md'
        after = dict(self.pages, **{new_path: page('New')})
        reg = {'entities': self.reg['entities']+[entity('Cnew', 'New')]}
        self.assertNotIn(new_path, self.classify(after=after, after_reg=reg)['link_pages'])

    def test_literal_code_and_markdown_attribute_changes_rejected(self):
        cases = [('`Target`', '`[[Target]]`'),
                 ('`` Target ``', '`` [[Target]] ``'),
                 ('```md\nTarget\n```', '```md\n[[Target]]\n```'),
                 ('~~~\nTarget\n~~~', '~~~\n[[Target]]\n~~~'),
                 ('    Target', '    [[Target]]'),
                 ('<code>Target</code>', '<code>[[Target]]</code>'),
                 ('<!-- Target -->', '<!-- [[Target]] -->'),
                 ('<span title="Target">X</span>', '<span title="[[Target]]">X</span>'),
                 ('[Target](https://example.org)', '[[[Target]]](https://example.org)'),
                 ('[go](Target)', '[go]([[Target]])')]
        for old, new in cases:
            with self.subTest(old=old):
                before = dict(self.pages, **{self.path: page(old)})
                after = dict(self.pages, **{self.path: page(new)})
                self.assertNotIn(self.path, self.classify(before=before, after=after)['link_pages'])

    def test_unchanged_code_does_not_prevent_safe_prose_link(self):
        before = dict(self.pages, **{self.path: page('`[[Other]]`\n\nA Target mechanism.')})
        after = self.proposed('`[[Other]]`\n\nA [[Target]] mechanism.')
        c = self.classify(before=before, after=after)
        self.assertEqual(len(c['link_changes']), 1)
        self.assertEqual(c['link_changes'][0]['name'], 'Target')

    def test_causal_math_comparisons_do_not_swallow_prose_as_html(self):
        old = '$p(x_t \\mid x_{<t})$\n\nA Target mechanism.\n\nTemperature $T>0$.'
        new = old.replace('A Target mechanism.', 'A [[Target]] mechanism.')
        before = dict(self.pages, **{self.path: page(old)})
        after = self.proposed(new)
        c = self.classify(before=before, after=after)
        self.assertIn(self.path, c['link_pages'])
        self.assertEqual([row['name'] for row in c['link_changes']], ['Target'])

    def test_math_mask_preserves_real_html_attributes_and_code_literals(self):
        for old_literal, new_literal in (
                ('<span title="Target">X</span>', '<span title="[[Target]]">X</span>'),
                ('<code>Target</code>', '<code>[[Target]]</code>')):
            old = '$x_{<t}$\n\n'+old_literal+'\n\n$T>0$'
            new = '$x_{<t}$\n\n'+new_literal+'\n\n$T>0$'
            before = dict(self.pages, **{self.path: page(old)})
            self.assertNotIn(self.path, self.classify(before=before, after=self.proposed(new))['link_pages'])

    def test_wrapping_block_markers_is_not_pure_navigation(self):
        for visible in ('# Heading', '## Heading', '1. item', '1) item', '- item', '+ item', '---', '===', '~~~'):
            with self.subTest(visible=visible):
                before = dict(self.pages, **{self.path: page(visible)})
                after = self.proposed('[[Target|'+visible+']]')
                self.assertNotIn(self.path, self.classify(before=before, after=after)['link_pages'])

    def test_label_boundary_whitespace_cannot_change_block_or_hardbreak(self):
        for visible in ('    Target', 'Target  '):
            before = dict(self.pages, **{self.path: page(visible)})
            after = self.proposed('[[Target|'+visible+']]')
            self.assertNotIn(self.path, self.classify(before=before, after=after)['link_pages'])

    def test_existing_effective_link_unchanged_must_not_be_removed(self):
        before = dict(self.pages, **{self.path: page('[[Other]]; A Target mechanism.')})
        after = self.proposed('[[Other]]; A [[Target]] mechanism.')
        c = self.classify(before=before, after=after)
        r = self.review(c, after, verdict='error')
        self.assertIn('[[Other]]; A Target', r['link_pages'][self.path])
        self.assertEqual(len(r['link_report']['removed_wrappers']), 1)

    def test_deleting_old_effective_wrapper_requires_full_review(self):
        before = dict(self.pages, **{self.path: page('A [[Target]] mechanism.')})
        after = dict(self.pages, **{self.path: page('A Target mechanism.')})
        c = self.classify(before=before, after=after)
        self.assertNotIn(self.path, c['link_pages'])
        self.assertIn('existing effective wrapper was removed', c['excluded'][self.path])

    def test_alias_retargeting_same_effective_binding_not_reviewed_or_removed(self):
        before = dict(self.pages, **{self.path: page('A [[Target]] mechanism.')})
        after = self.proposed('A [[Alias|Target]] mechanism.')
        c = self.classify(before=before, after=after)
        self.assertEqual(c['link_changes'], [])
        r = self.review(c, after, verdict='error')
        self.assertEqual(self.calls, [])
        self.assertIn('[[Alias|Target]]', r['link_pages'][self.path])

    def test_registry_redlink_activation_detected_on_byte_identical_page(self):
        pages = dict(self.pages, **{self.path: page('A [[Target]] mechanism.')})
        old_reg = {'entities': [self.old, self.other]}
        c = self.classify(before=pages, after=pages, before_reg=old_reg)
        self.assertIn(self.path, c['link_pages'])
        self.assertEqual(c['link_changes'][0]['kind'], 'redlink_activation')
        r = self.review(c, pages, verdict='error')
        self.assertIn('A Target mechanism.', r['link_pages'][self.path])
        self.assertNotIn('[[Target]]', r['link_pages'][self.path])

    def test_registry_alias_redirect_is_reviewed(self):
        pages = dict(self.pages, **{self.path: page('A [[Alias|Target]] mechanism.')})
        reg = copy.deepcopy(self.reg)
        reg['entities'][1]['aliases'] = []
        reg['entities'][2]['aliases'] = ['Alias']
        c = self.classify(before=pages, after=pages, after_reg=reg)
        self.assertEqual(c['link_changes'][0]['kind'], 'changed_binding')
        r = self.review(c, pages, reg, verdict='error')
        self.assertIn('A Target mechanism.', r['link_pages'][self.path])

    def test_casefold_only_no_unicode_accent_folding(self):
        after = self.proposed('A [[Tárget|Target]] mechanism.')
        c = self.classify(after=after)
        r = self.review(c, after)
        self.assertEqual(self.calls, [])
        self.assertIn('A Target mechanism.', r['link_pages'][self.path])

    def test_unresolved_new_link_unknown_and_removed_without_fake_role(self):
        after = self.proposed('A [[Missing|Target]] mechanism.')
        r = self.review(self.classify(after=after), after)
        self.assertEqual(self.calls, [])
        self.assertIsNone(r['link_report']['stage'])
        self.assertEqual(r['link_report']['decisions'][0]['origin'], 'deterministic_target_gate')
        self.assertIn('A Target mechanism.', r['link_pages'][self.path])

    def test_missing_target_final_definition_unknown(self):
        after = self.proposed()
        c = self.classify(after=after)
        r = review_link_only_changes(c, {self.path: after[self.path]}, self.reg, self.stage())
        self.assertEqual(self.calls, [])
        self.assertEqual(r['link_report']['decisions'][0]['verdict'], 'unverified')

    def test_final_authored_target_body_used_not_classification_snapshot(self):
        after = self.proposed()
        c = self.classify(after=after)
        final = dict(after)
        final[self.target['markdown_path']] = page('FINAL authored target definition.', 'Target')
        r = self.review(c, final)
        sent = self.calls[0][3]['targets'][self.target['markdown_path']]
        self.assertIn('FINAL authored', sent['body'])
        self.assertEqual(set(r['link_pages']), {self.path})
        self.assertEqual(final[self.target['markdown_path']], page('FINAL authored target definition.', 'Target'))

    def test_missing_or_duplicate_model_verdict_unwraps_all(self):
        c = self.classify(after=self.proposed())
        for rows in ([], [{'id': c['link_changes'][0]['id'], 'verdict': 'supported', 'reason': 'yes'}]*2):
            def broken(*args, **kwargs):
                return {'decisions': rows, 'review': []}
            r = review_link_only_changes(c, self.proposed(), self.reg, broken)
            self.assertIn('A Target mechanism.', r['link_pages'][self.path])
            self.assertIsNotNone(r['link_report']['stage_error'])
            self.assertEqual(r['link_report']['raw_audit']['decisions'], rows)

    def test_stage_exception_unwraps_and_records_failed_review(self):
        def broken(*args, **kwargs):
            raise RuntimeError('real CLI interrupted')
        r = review_link_only_changes(self.classify(after=self.proposed()), self.proposed(), self.reg, broken)
        self.assertIn('A Target mechanism.', r['link_pages'][self.path])
        self.assertIn('real CLI interrupted', r['link_report']['stage_error'])
        self.assertIsNone(r['link_report']['raw_audit'])

    def test_final_page_or_registry_mutation_blocks_review(self):
        c = self.classify(after=self.proposed())
        with self.assertRaises(ValueError):
            self.review(c, self.proposed('A changed [[Target]] mechanism.'))
        changed = copy.deepcopy(self.reg)
        changed['entities'][1]['aliases'].append('new')
        with self.assertRaises(ValueError):
            self.review(c, self.proposed(), changed)

    def test_ambiguous_alias_registry_disables_optimization(self):
        reg = copy.deepcopy(self.reg)
        reg['entities'][2]['aliases'] = ['Target']
        c = self.classify(after=self.proposed(), after_reg=reg)
        self.assertEqual(c['link_pages'], {})
        self.assertIn('ambiguous registry alias', c['excluded'][self.path])

    def test_real_anchor_required(self):
        after = self.proposed('A [[Target#method|Target]] mechanism.')
        c = self.classify(after=after)
        r = self.review(c, after)
        self.assertEqual(self.calls, [])
        self.assertEqual(r['link_report']['decisions'][0]['verdict'], 'unverified')
        after[self.target['markdown_path']] = page('## Method\nFinal definition.', 'Target')
        r = self.review(c, after)
        self.assertIn('[[Target#method|Target]]', r['link_pages'][self.path])

    def test_anchor_literal_in_code_is_not_an_actual_id(self):
        after = self.proposed('A [[Target#missing|Target]] mechanism.')
        c = self.classify(after=after)
        after[self.target['markdown_path']] = page('```\nid="missing"\n```', 'Target')
        r = self.review(c, after)
        self.assertEqual(self.calls, [])
        self.assertEqual(r['link_report']['decisions'][0]['verdict'], 'unverified')

    def test_final_title_alias_can_no_longer_bind_prepared_link(self):
        before = copy.deepcopy(self.pages)
        before[self.target['markdown_path']] = page('Target definition.', 'SpecialTitle')
        after = dict(before, **{self.path: page('A [[SpecialTitle|Target]] mechanism.')})
        c = self.classify(before=before, after=after)
        after[self.target['markdown_path']] = page('Target definition.', 'ChangedTitle')
        r = self.review(c, after)
        self.assertEqual(self.calls, [])
        self.assertEqual(r['link_report']['decisions'][0]['verdict'], 'unverified')

    def test_unchanged_metadata_link_activation_requires_full_review(self):
        pages = dict(self.pages, **{self.path: page('Body.', extra='infobox:\n  method: "[[Target]]"\n')})
        old_reg = {'entities': [self.old, self.other]}
        c = self.classify(before=pages, after=pages, before_reg=old_reg)
        self.assertNotIn(self.path, c['link_pages'])
        self.assertIn('metadata link binding changed', c['excluded'][self.path])
        self.assertIn(self.path, c['requires_full_review'])

    def test_protected_literal_activation_is_conservative_full_review(self):
        pages = dict(self.pages, **{self.path: page('`[[Target]]`')})
        old_reg = {'entities': [self.old, self.other]}
        c = self.classify(before=pages, after=pages, before_reg=old_reg)
        self.assertNotIn(self.path, c['link_pages'])
        self.assertIn(self.path, c['requires_full_review'])

    def test_body_activation_already_link_reviewed_not_double_full_reviewed(self):
        pages = dict(self.pages, **{self.path: page('A [[Target]] mechanism.')})
        old_reg = {'entities': [self.old, self.other]}
        c = self.classify(before=pages, after=pages, before_reg=old_reg)
        self.assertIn(self.path, c['link_pages'])
        self.assertNotIn(self.path, c['requires_full_review'])

    def test_unsupported_activation_cannot_vanish_from_review(self):
        pages = dict(self.pages, **{self.path: page('A [[Target|*emphasized*]] mechanism.')})
        old_reg = {'entities': [self.old, self.other]}
        c = self.classify(before=pages, after=pages, before_reg=old_reg)
        self.assertNotIn(self.path, c['link_pages'])
        self.assertIn(self.path, c['requires_full_review'])

    def test_ambiguous_registry_demands_full_review_of_all_old_pages(self):
        reg = copy.deepcopy(self.reg)
        reg['entities'][2]['aliases'] = ['Target']
        c = self.classify(after=self.proposed(), after_reg=reg)
        self.assertEqual(set(c['requires_full_review']), set(self.pages))

    def test_unregistered_unchanged_index_does_not_enter_article_review(self):
        pages = dict(self.pages, **{'index.md': '# Site index\n'})
        c = self.classify(before=pages, after=pages)
        self.assertNotIn('index.md', c['requires_full_review'])

    def test_protected_literal_tokens_never_submitted(self):
        before = dict(self.pages, **{self.path: page('```\n[[Other]]\n```\n\nA Target mechanism.')})
        after = self.proposed('```\n[[Other]]\n```\n\nA [[Target]] mechanism.')
        self.review(self.classify(before=before, after=after), after)
        links = self.calls[0][3]['links']
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0]['label'], 'Target')
        self.assertNotIn('Other', self.calls[0][3]['targets'])


if __name__ == '__main__':
    unittest.main()
