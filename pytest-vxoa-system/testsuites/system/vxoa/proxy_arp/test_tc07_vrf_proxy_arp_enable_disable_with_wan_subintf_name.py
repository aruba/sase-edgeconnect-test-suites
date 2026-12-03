import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_proxy_arp_temp import SystemVxoaVrfProxyARPTemp

pytestmark = [
    pytest.mark.test_vrf_proxy_arp,
    pytest.mark.test_tc07_vrf_proxy_arp_enable_disable_with_wan_subintf_name
]
class TestTc07VrfProxyARPEnableDisableWithWanSubintfName(SystemVxoaVrfProxyARPTemp, TestCase):
    """
    VXOA-: Check enable and disable proxy ARP on wan sub-interface with Default and Non-default segment using interface name
    Features: VRF, ARP, Proxy-ARP, Security policy
    author: Anil Rao
    """

    def init(self):
        self.zones = ["Default"]
        self.vrfs_sp1 = ["Default"]
        self.vlan_100 = "100"
        self.wan0_sub_int_ip1 = self.drive_data["sub_interface_ip"][1]
        self.wan0_sub_int_gw = self.drive_data["sub_interface_nw"][1]
        self.update_dep_wan0_100 = [
            {
                "vrf": self.vrfs_sp1[0],
                "zone": self.zones[0],
                "label": self.all_wan_labels[0],
                "ip": self.wan0_sub_int_ip1,  #ECVA lan0.100 sub ifcae ip - <redacted-ip>/24
                "vlan": self.vlan_100
            }]

    def test_tc07_vrf_proxy_arp_enable_disable_with_wan_subintf_name(self):
        self.step.genStep("Update deployment profile of ECVA with wan0.100 interface in Default segment and Default zone")
        self.add_sub_interface(self.sp1, self.apply_vrf_interface[3], self.wan0_sub_int_ip1, vlan=self.vlan_100, wanNexthop=self.wan0_sub_int_gw,
                               update_dep=self.update_dep_wan0_100[0])

        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[6], label_name=False, enable=True)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[6], status=True),
                    "Proxy-arp is not enabled on {}".format(self.apply_vrf_interface[6]))
        self.step.genStep("Now Disable Proxy ARP on {}".format(self.apply_vrf_interface[6]))
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[6], label_name=False, enable=False)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[6], status=False),
                    "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[6]))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.del_sub_interface(self.sp1, self.apply_vrf_interface[3], self.wan0_sub_int_ip1, vlan=self.vlan_100)
            self.update_deployment_profile_vrf(self.sp1)
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)