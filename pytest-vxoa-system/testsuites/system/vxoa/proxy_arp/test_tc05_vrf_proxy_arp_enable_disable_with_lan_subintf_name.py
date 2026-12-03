import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_proxy_arp_temp import SystemVxoaVrfProxyARPTemp

pytestmark = [
    pytest.mark.test_vrf_proxy_arp,
    pytest.mark.test_tc05_vrf_proxy_arp_enable_disable_with_default_vrf_lan_subintf_name
]
class TestTc05VrfProxyARPEnableDisableWithDefaultVrfLanSubintfName(SystemVxoaVrfProxyARPTemp, TestCase):
    """
    VXOA-: Check enable and disable proxy ARP on lan sub-interface with Default and Non-default segment using interface name
    Features: VRF, ARP, Proxy-ARP, Security policy
    author: Anil Rao
    """

    def init(self):
        self.zones = ["Default"]
        self.vrfs_sp1 = ["Default"]
        self.vlan_100 = "100"
        self.lan0_sub_int_ip1 = self.drive_data["sub_interface_ip"][0]
        self.update_dep_lan0_100 = [
            {
                "vrf": self.vrfs_sp1[0],
                "zone": self.zones[0],
                "label": self.all_lan_labels[0],
                "ip": self.lan0_sub_int_ip1,  #ECVA lan0.100 sub ifcae ip - <redacted-ip>/24
                "vlan": self.vlan_100
            }]

    def test_tc05_vrf_proxy_arp_enable_disable_with_default_vrf_lan_subintf_name(self):
        self.step.genStep("Update deployment profile of ECVA with lan0 interface in Default segment and Default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.apply_vrf_interface[0]],
                                           vrfs=[self.apply_vrf_segments[0]], zones=[self.zones[0]])
        self.step.genStep("Update deployment profile of ECVA with lan0.100 interface in Default segment and Default zone")
        self.add_sub_interface(self.sp1, self.apply_vrf_interface[0], self.lan0_sub_int_ip1, vlan=self.vlan_100,
                               update_dep=self.update_dep_lan0_100[0])

        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=True)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], status=True),
                    "Proxy-arp is not enabled on {}".format(self.apply_vrf_interface[5]))
        self.step.genStep("Now Disable Proxy ARP on {}".format(self.apply_vrf_interface[5]))
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=False)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], status=False),
                    "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[5]))

        self.step.genStep("Configure {} segment on {} interface".format(self.apply_vrf_segments[1], self.apply_vrf_interface[5]))
        self.update_dep_lan0_100 = [
            {"phy_interface": self.apply_vrf_interface[0],
             "vrf": self.apply_vrf_segments[1],
             "zone": self.zones[0],
             }]
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.apply_vrf_interface[0]],
                                           vrfs=[self.apply_vrf_segments[1]], zones=[self.zones[0]],
                                           sub_int_update=True, sub_interfaces=self.update_dep_lan0_100)

        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=True)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], status=True),
                    "Proxy-arp is not enabled on {}".format(self.apply_vrf_interface[5]))
        self.step.genStep("Now Disable Proxy ARP on {}".format(self.apply_vrf_interface[5]))
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=False)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], status=False),
                    "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[5]))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.del_sub_interface(self.sp1, self.apply_vrf_interface[0], self.lan0_sub_int_ip1, vlan=self.vlan_100)
            self.update_deployment_profile_vrf(self.sp1)
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)