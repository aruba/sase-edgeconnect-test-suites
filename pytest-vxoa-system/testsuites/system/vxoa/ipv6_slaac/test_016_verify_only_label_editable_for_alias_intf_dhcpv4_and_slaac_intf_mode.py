import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_016_verify_only_label_editable_for_alias_intf_dhcpv4_and_slaac_intf_mode
]
class Test016VerifyOnlyLabelEditableForAliasIntfDhcpv4AndSlaacIntfMode(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75094: Deployment with DHCPv4+SLAAC: Verify alias interface have only label editable.
    Other options FW Mode and Bandwidth will inherit values from primary and be un-editable.

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the Deployment page wan1 interface to get DHCP IPv4 and SLAAC IPv6 addresses.
        2. Verify alias interface have only label editable.
        3. Verify FW Mode and Bandwidth will inherit values from primary and be un-editable.
    """

    def init(self):
        self.wan_intf = self.dep_interfaces[1]                                        # wan1
        self.fw_modes = self.drive_data['fw_modes']
        self.labels = self.drive_data['all_wan_labels']
        self.bw = 6000

    def test_016_verify_only_label_editable_for_alias_intf_dhcpv4_and_slaac_intf_mode(self):
        self.config_dhcpv4_and_slaac_ips_on_wan_intf(self.sps[0], wan_intf=self.wan_intf, ipv4_label=self.labels[2],
                                                      fw_mode=self.fw_modes[1], bw=self.bw)
        time.sleep(60)
        alias_intf_ip = self.get_ipv4_address(self.spsessions[0], self.wan_intf, is_secondary_addr=True)
        self.sp_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        for modeIf in self.sp_deployment["modeIfs"]:
            if modeIf["ifName"] == self.wan_intf:
                for intf in modeIf["applianceIPs"]:
                    if intf['ip'] == alias_intf_ip:
                        intf['label'] = str(self.get_label_id(self.sps[0], "wan", label_name=self.labels[3]))
                        break
                break
        self.step.genStep("Change the alias interface label from '%s' to '%s'." % (self.labels[2], self.labels[3]))
        appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, self.sps[0])
        self.step.genStep("Verify the alias interface label changed to '%s'" % self.labels[3])
        self.sp_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        for modeIf in self.sp_deployment["modeIfs"]:
            if modeIf["ifName"] == self.wan_intf:
                for intf in modeIf["applianceIPs"]:
                    if intf['ip'] == alias_intf_ip:
                        alias_intf_label = intf['label']
                        break
                break
        act_label = self.get_label_name(self.sps[0], interface_type='wan', label_id=alias_intf_label)
        exp_label = self.labels[3]
        self.step.genInfo('Alias interface actual label is: %s; expected label is: %s.' % (act_label, exp_label))
        assert_equal(act_label, exp_label,
                     'Alias interface actual label is: %s; expected label is: %s.' % (act_label, exp_label))

        self.step.genStep(
            "Try to change the FW Mode from '%s' to '%s' for alias interface and verify it can not be changed." % (
            self.fw_modes[1], self.fw_modes[2]))
        self.sp_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        for modeIf in self.sp_deployment["modeIfs"]:
            if modeIf["ifName"] == self.wan_intf:
                for intf in modeIf["applianceIPs"]:
                    if intf['ip'] == alias_intf_ip:
                        intf['harden'] = self.get_fwmode_id(self.fw_modes[2])
                        break
                break
        is_alias_intf_fwmode_changed = False
        try:
            appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, self.sps[0])
            is_alias_intf_fwmode_changed = True
        except Exception as e:
            self.step.genInfo("As expected exception: %s occurred" % e)
        assert_false(is_alias_intf_fwmode_changed,
                     'Alias interface FW mode should not be editable, but able to edit it.')

        self.step.genStep(
            "Try to change the bandwidth from '%s' to '8000' for alias interface and verify it can not be changed." % self.bw)
        self.sp_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        for modeIf in self.sp_deployment["modeIfs"]:
            if modeIf["ifName"] == self.wan_intf:
                for intf in modeIf["applianceIPs"]:
                    if intf['ip'] == alias_intf_ip:
                        intf['maxBW']['outbound'] = '8000'
                        break
                break
        is_alias_intf_bw_changed = False
        try:
            appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, self.sps[0])
            is_alias_intf_bw_changed = True
        except Exception as e:
            self.step.genInfo("As expected exception: %s occurred" % e)
        assert_false(is_alias_intf_bw_changed, 'Alias interface bandwidth should not be editable, but able to edit it.')

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


