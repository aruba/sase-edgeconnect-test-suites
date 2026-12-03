import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_proxy_arp_temp import SystemVxoaVrfProxyARPTemp

pytestmark = [
    pytest.mark.test_vrf_proxy_arp,
    pytest.mark.test_tc04_vrf_proxy_arp_enable_disable_with_wan_intf_label
]
class TestTc04VrfProxyARPEnableDisableWithWanIntfLabel(SystemVxoaVrfProxyARPTemp, TestCase):
    """
    VXOA-: Check enable and disable proxy ARP on wan interface with Default segment using interface Label
    Features: VRF, ARP, Proxy-ARP, Security policy
    author: Anil Rao
    """

    def test_tc04_vrf_proxy_arp_enable_disable_with_wan_intf_label(self):
        self.configure_proxy_arp(sp=self.sp1, interface=self.all_wan_labels[0], label_name=True, enable=True)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[3], status=True),
                    "Proxy-arp is not enabled on {}".format(self.apply_vrf_interface[3]))
        self.step.genStep("Now Disable Proxy ARP on {}".format(self.apply_vrf_interface[3]))
        self.configure_proxy_arp(sp=self.sp1, interface=self.all_wan_labels[0], label_name=True, enable=False)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[3], status=False),
                    "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[3]))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)