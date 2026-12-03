import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_zz_teardown_bgp_ipv6
]
class TestZzTeardownBgpIPv6(SystemVxoaBgpIPv6, TestCase):
    """
    Teardown testcase for BGP IPv6.

    Steps:
    1. Remove applied overlay.
    2. Remove IPv6 static routes on both the appliances.
    3. Remove IPv6 routes on the VRs.
    4. Remove IPv6 interfaces on the VRs.
    5. Disable IPv6 unicast routing on the VRs.
    6. Restore ECVA and ECVB appliances deployment from init conf.

    Test bed: SQA_Auto_VRF6

    Category/group: Routing
    Feature: BGP IPv6
    author: npadala
    """
    def init(self):
        self.BIO = self.drive_data["BIO"][0]
        self.vr_names = self.drive_data['vrs'][1:7]
        self.vrs = createSpecificVRInfo(self.vr_names)

    def test_zz_teardown_bgp_ipv6(self):
        self.removeBIO()

        self.removeStaticRoutesOnSp(self.ecva, prefixes=self.ecva_default_seg_ipv6_static_rts)
        self.removeStaticRoutesOnSp(self.ecvb, prefixes=self.ecvb_default_seg_ipv6_static_rts)
        self.confIPv6StaticRtsInVr(self.vrs[1], [{'route': x, 'nh': 'Null0'} for x in self.vr3_ipv6_static_rts], remove=True)
        self.confIPv6StaticRtsInVr(self.vrs[2], [{'route': x, 'nh': 'Null0'} for x in self.vr4_ipv6_static_rts], remove=True)
        self.confIPv6StaticRtsInVr(self.vrs[3], [{'route': x, 'nh': 'Null0'} for x in self.vr5_ipv6_static_rts], remove=True)
        self.confIPv6StaticRtsInVr(self.vrs[4], [{'route': x, 'nh': 'Null0'} for x in self.vr6_ipv6_static_rts], remove=True)
        self.confIPv6StaticRtsInVr(self.vrs[5], [{'route': x, 'nh': 'Null0'} for x in self.vr7_ipv6_static_rts], remove=True)

        self.step.genStep("Remove static route '%s' on %s %s segment " %
                          ((self.drive_data['vr3_g1_ipv6'][0].split("::")[0] + '::/64'), self.ecva['name'],
                           self.default_segment))
        self.removeStaticRoutesOnSp(self.ecva, segment="Default",
                                     prefixes=[self.drive_data['vr3_g1_ipv6'][0].split("::")[0] + '::/64'])
        self.step.genStep("Remove static route '%s' on %s " %
                          (self.drive_data['ecva_wan2_ipv6'][0].split("::")[0] + '::/64', self.vrs[0]['name']))
        self.confIPv6StaticRtsInVr(self.vrs[0],
                                   [{'route': self.drive_data['ecva_wan2_ipv6'][0].split("::")[0] + '::/64',
                                     'nh': self.drive_data['vr2_g2_ipv6'][0].split("/")[0]}], remove=True)

        self.confIPv6Intfcs(self.vrs[0], 'g1', self.drive_data['vr2_g1_ipv6'][0], remove=True)
        self.confIPv6Intfcs(self.vrs[0], 'g2', self.drive_data['vr2_g2_ipv6'][0], remove=True)
        self.confIPv6Intfcs(self.vrs[1], 'g1', self.drive_data['vr3_g1_ipv6'][0], remove=True)
        self.confIPv6Intfcs(self.vrs[2], 'g1', self.drive_data['vr4_g1.10_ipv6'][0], vlan_id=10, remove=True)
        self.confIPv6Intfcs(self.vrs[3], 'g1', self.drive_data['vr5_g1_ipv6'][0], remove=True)
        self.confIPv6Intfcs(self.vrs[5], 'g1', self.drive_data['vr7_g1_ipv6'][0], remove=True)

        self.step.genStep("Disable IPv6 routing on Cisco Vrs: %s" % self.vr_names)
        for vr in self.vrs:
            vr['vr_sess'].execute("conf t")
            vr['vr_sess'].execute("no ipv6 unicast-routing")
            vr['vr_sess'].execute("end")
            vr['vr_sess'].execute("write mem")

        self.step.genStep("Restore deployment for both the appliances using the data from init conf.")
        cmds = ["no system router rtr1", "no system router rtr2", "no system router rtr3", "no system router rtr4",
                "no system router rtr5"] + [x for x in self.ecva['init_script'].splitlines() if 'system rout' in x]
        for cmd in cmds: self.ecva_session.execute(cmd)

        cmds = ["no system router rtr1", "no system router rtr2", "no system router rtr3", "no system router rtr4",
                "no system router rtr5", "no system router rtr6", "no system router rtr7"] \
               + [x for x in self.ecvb['init_script'].splitlines() if 'system rout' in x]
        for cmd in cmds: self.ecvb_session.execute(cmd)

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

