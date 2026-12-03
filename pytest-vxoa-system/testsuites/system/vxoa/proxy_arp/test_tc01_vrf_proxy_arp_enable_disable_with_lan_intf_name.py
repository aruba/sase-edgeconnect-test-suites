import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_proxy_arp_temp import SystemVxoaVrfProxyARPTemp

pytestmark = [
    pytest.mark.test_vrf_proxy_arp,
    pytest.mark.test_tc01_vrf_proxy_arp_enable_disable_with_lan_intf_name
]
class TestTc01VrfProxyARPEnableDisableWithLanIntfName(SystemVxoaVrfProxyARPTemp, TestCase):
    """
    VXOA-: Check enable and disable proxy ARP on lan interface with Default and Non-default segment using interface name
    Features: VRF, ARP, Proxy-ARP, Security policy
    author: Anil Rao
    """

    def test_tc01_vrf_proxy_arp_enable_disable_with_lan_intf_name(self):
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], label_name=False, enable=True)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], status=True),
                    "Proxy-arp is not enabled on {}".format(self.apply_vrf_interface[0]))
        self.step.genStep("Now Disable Proxy ARP on {}".format(self.apply_vrf_interface[0]))
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], label_name=False, enable=False)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], status=False),
                    "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[0]))

        self.step.genStep("Configure {} segment on {} interface".format(self.apply_vrf_segments[1], self.apply_vrf_interface[0]))
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.apply_vrf_interface[0]],
                                           vrfs=[self.apply_vrf_segments[1]])

        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], label_name=False, enable=True)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], status=True),
                    "Proxy-arp is not enabled on {}".format(self.apply_vrf_interface[0]))
        self.step.genStep("Now Disable Proxy ARP on {}".format(self.apply_vrf_interface[0]))
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], label_name=False, enable=False)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], status=False),
                    "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[0]))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.update_deployment_profile_vrf(self.sp1)
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)