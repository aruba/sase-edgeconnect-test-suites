import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc07_vrf_OCI_vrrp_over_local_intf
]
class Test07VrfOCIVrrpLocalIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71409: Testcase to orphan child interface for VRRP interface
    testcase: 10
    Test steps:
    1. To configure vrrp update lan0 interface ip on ecva2
    2. Configure VRRP between ecva1 and ecva2
    3. Verify VRRP is up and ecva1 is master
    4. Delete the interface on deployment page using CLI command
    5. Verify ecva2 is master
    6. Restore lan0 interface on ecva1 using init config
    7. Verify VRRP is up and ecva1 is master
    Category/group: routing, interfaces
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.vrrp_ip = self.tb_params['VRRP_AB-IP']
        self.spa1_intf_lan0 = self.dep_interfaces[3]
        self.rtr = self.rtrs[0]

    def test_tc07_vrf_OCI_vrrp_over_local_intf(self):
        self.update_deployment_profile(self.spa1, all_update=False, ip_update=True, ips=[self.tb_params['ecva1-lan0']],
                                       interfaces=[self.spa1_intf_lan0])
        self.config_vrrp(130, self.vrrp_ip, self.spa1)
        self.config_vrrp(128, self.vrrp_ip, self.spa2)
        self.verify_vrrp(self.spa1, self.vrrp_state_master)
        self.remove_intf_cli(self.allspsessions[0], self.rtr)
        data = self.getInterfaceStatus(self.spa1, self.spa1_intf_lan0)
        self.step.genInfo(data)
        self.verify_vrrp(self.spa2, self.vrrp_state_master)
        self.restore_intf_cli(self.allspsessions[0], self.rtr)
        self.update_deployment_profile(self.spa1, all_update=False, ip_update=True, ips=[self.tb_params['ecva1-lan0']],
                                       interfaces=[self.spa1_intf_lan0])
        self.config_vrrp(130, self.vrrp_ip, self.spa1)
        self.verify_vrrp(self.spa1, self.vrrp_state_master)

    def tearDown(self):
        self.restore_intf_cli(self.allspsessions[0], self.rtr)
        self.delete_vrrp(self.spa1)
        self.delete_vrrp(self.spa2)
