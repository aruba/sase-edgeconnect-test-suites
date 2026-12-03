import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_flow_page_changes,
    pytest.mark.test_VRF_flow_page_ZZ_suite_teardown
]
class TestVrfDatapaSuiteTeardown(SystemVrfDatapathTemp, TestCase):
    """
    GMS-19699
    Delete overlay
    Delete subinterfaces if any.
    Delete two non default segments (Red, Green (csv file "all_segments"))
    author: shankar rajappa
    """
    def init(self):
        pass
    def test_VRF_flow_page_ZZ_suite_teardown(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        sps = [self.sp1,self.sp2]
        for spa in sps:
            for iface in self.lan_ifaces: #lan0/lan1
                self.del_sub_interface(spa, iface, eval("self.lan"+str(self.lan_ifaces.index(iface))+"_subiface_ip")[sps.index(spa)]) #self.lan0_subinterface_ip/ self.lan1_subinterface_ip
                self.del_sub_interface(spa, iface, eval("self.lan"+str(self.lan_ifaces.index(iface))+"_subiface_ip")[sps.index(spa)], vlan=eval("self.lan"+str(sps.index(spa))+"_vlan")[0]) #self.lan0_vlan/self.lan1_vlan
        self.delete_segments() #will delete all non default vrfs, before that it will update vrf and zone to default
