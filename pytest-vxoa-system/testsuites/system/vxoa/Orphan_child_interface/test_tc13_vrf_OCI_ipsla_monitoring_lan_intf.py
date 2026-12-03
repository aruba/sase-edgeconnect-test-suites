import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp

pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc13_vrf_OCI_ipsla_monitoring_lan_intf
]
class Test13VrfOCIIpslaMonitorLanIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71415: Testcase to orphan child interface for IPSLA interface monitoring
    testcase: 18
    Test steps:
    1. Configure IPSLA for lan2 interface of ecva2
    2. Verify IPSLA state is Up
    3. Bring down lan2 interface in ecva2 and verify intf is down
    4. Verify IPSLA state is Down
    5. Bring up lan2 interface in ecva2 and verify intf is UP
    6. Verify IPSLA state is Up
    7. Delete lan2 interface on Deployment page of ecva2
    8. Verify IPSLA state is Up, IPSLA won't go down due to #VXOA-68879
    9. Re-add lan2 interface on Deployment page of ecva2
    10. Verify IPSLA state is Up
    Category/group: routing, interfaces
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.ipsla_manager = self.drive_data['mgr_port_monitor'][0]
        self.ipsla_interface = self.spa2_intf_lan2
        self.up_action = "def-alarm"
        self.down_action = "alarm"
        self.ipsla_interval = 30
        self.rtr = self.rtrs[1]

    def test_tc13_vrf_OCI_ipsla_monitoring_lan_intf(self):
        self.configIPSLAForInterface(self.spa2, interface=self.ipsla_interface)
        self.checkIPSLAStateUp(self.spa2)
        self.down_interface(self.spa2, self.spa2_intf_lan2)
        data = self.getInterfaceStatus(self.spa2, self.spa2_intf_lan2)
        self.step.genInfo(data)
        self.checkIPSLAStateUp(self.spa2, status='Down')
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.checkIPSLAStateUp(self.spa2)
        self.remove_intf_cli(self.spsession[self.spa2['name']], self.rtr)
        self.checkIPSLAStateUp(self.spa2)           # VXOA-68879
        self.restore_intf_cli(self.spsession[self.spa2['name']], self.rtr)
        self.checkIPSLAStateUp(self.spa2)

    def tearDown(self):
        self.deleteIPSLARule(self.spa2)
        self.up_interface(self.spa2, self.spa2_intf_lan2)
