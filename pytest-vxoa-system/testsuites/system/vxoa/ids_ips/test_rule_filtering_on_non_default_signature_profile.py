import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_rule_filtering_on_non_default_signature_profile
]
class TestRuleFilteringOnNonDefaultSignatureProfile(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify rule filtering on non default signature profile
    VXOA-XXXXX
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IPS Lookaside"
      2. Create non-default signature profile
      3. Get all ids/ips rules in non-default profile and make sure total count is greater than 1000 (random check)
      4. Filter signature rules by name and verify rule count
      5. Filter signature rules by description and verify rule count
      6. Filter signature rules by ID and verify rule count
      7. Filter signature rules by Name/Description and Action(Drop) and verify rule count
      8. Filter signature rules by Name/Description and Action(Inspect) and verify rule count
      9. Now, apply the non-default profile created above to appliances
     10. Repeat steps 3 to 8
     11. Apply default profile to appliances
     12. Delete non-default profile created above
    """

    def init(self):
        self.default_profile = "Default"
        self.non_default_profile = "custom1"

    def test_rule_filtering_on_non_default_signature_profile(self):
        self.apply_ids_ips(mode='ips_lookaside')
        self.create_signature_profile(profile=self.non_default_profile)
        for case in ["profile_not_applied", "profile_applied"]:
            if case == "profile_applied":
                self.apply_signature_profile_to_appliance(self.ids_sps_name, self.non_default_profile)
            self.step.genStep("Get all ids/ips rules")
            entire_rules_data = self.get_ids_ips_rules(profile=self.non_default_profile)
            total_rules_count = len(entire_rules_data)
            assert_true(total_rules_count > 1000, "Total ids/ips rules count is less than 1000, expect it to be more than that")

            self.step.genStep("Filter signature rules by name")
            # Pick the rule at 1/3 position in entire rules_data
            rule_index = int(len(entire_rules_data) / 3)
            rule = entire_rules_data[rule_index]
            rule_name = rule['name']
            rules_data = self.get_ids_ips_rules(profile=self.non_default_profile, filter=rule_name)
            rules_count = len(rules_data)
            self.step.genInfo("Expecting rules count be greater than or equal to 1 and less than total rules count (%s); Actual: %s" % (total_rules_count, rules_count))
            assert_true(1 <= rules_count < total_rules_count, "Expecting rules count be greater than or equal to 1 and less than total rules count (%s); Actual: %s" % (total_rules_count, rules_count))

            self.step.genStep("Filter signature rules by description")
            self.step.genInfo("Expecting only one rule to match for this filter")
            # Pick the rule at 1/4 position in entire rules_data
            rule_index = int(len(entire_rules_data) / 4)
            rule = entire_rules_data[rule_index]
            rule_description = rule['description']
            if rule_description == '':   # Some rules doesn't have any description
                for i in range(rule_index+1, rule_index+100):
                    rule = entire_rules_data[i]
                    rule_description = rule['description']
                    if rule_description:
                        break
            if rule_description:
                rules_data = self.get_ids_ips_rules(profile=self.non_default_profile, filter=rule_description)
                rules_count = len(rules_data)
                msg = "Expecting rules count be greater than or equal to 1 and less than total rules count (%s); Actual: %s" % (
                    total_rules_count, rules_count)
                self.step.genInfo(msg)
                assert_true(1 <= rules_count < total_rules_count, msg)
            else:
                self.step.genInfo("Couldn't identify rule with non-empty description, so this test is kind of skipped")

            self.step.genStep("Filter signature rules by ID")
            # Pick the rule ID of the rule in the middle of entire rules_data
            rule_id = entire_rules_data[int(len(entire_rules_data) / 2)]['id']
            self.step.genInfo("Filter signature rules by ID %s" % rule_id)
            self.step.genInfo("Expecting only one rule to match for this filter")
            rules_data = self.get_ids_ips_rules(profile=self.non_default_profile, filter=rule_id)
            rules_count = len(rules_data)
            self.step.genInfo("Expected Rule Count: 1, Actual: %s" % rules_count)
            assert_true(rules_count == 1, "Expecting rules count to be 1, actual: %s" % rules_count)

            self.step.genStep("Filter signature rules by Name/Description and Action(Drop)")
            exp_rules_count = 0
            exp_rules = []
            for rule in entire_rules_data:
                if ("bittorrent" in rule['name'].lower() or "bittorrent" in rule['description'].lower()) and rule['action'] == 'drop':
                    exp_rules_count += 1
                    exp_rules.append(rule)
            rules_data = self.get_ids_ips_rules(profile=self.non_default_profile, filter="BitTorrent", signatureAction='drop')
            rules_count = len(rules_data)
            self.step.genInfo("Expected Rules Count: %s, Actual: %s" % (exp_rules_count, rules_count))
            assert_true(exp_rules_count == rules_count, "Expected Rules Count: %s, Actual: %s" % (exp_rules_count, rules_count))

            self.step.genStep("Filter signature rules by Name/Description and Action(Inspect)")
            exp_rules_count = 0
            for rule in entire_rules_data:
                if ("BitTorrent" in rule['name'] or "BitTorrent" in rule['description']) and rule['action'] == 'inspect':
                    exp_rules_count += 1
            rules_data = self.get_ids_ips_rules(profile=self.non_default_profile, filter="BitTorrent", signatureAction='inspect')
            rules_count = len(rules_data)
            self.step.genInfo("Expected Rules Count: %s, Actual: %s" % (exp_rules_count, rules_count))
            assert_true(exp_rules_count == rules_count, "Expected Rules Count: %s, Actual: %s" % (exp_rules_count, rules_count))

    def clear_config(self):
        self.apply_signature_profile_to_appliance(self.ids_sps_name, self.default_profile)
        self.delete_signature_profile(self.non_default_profile)


        



