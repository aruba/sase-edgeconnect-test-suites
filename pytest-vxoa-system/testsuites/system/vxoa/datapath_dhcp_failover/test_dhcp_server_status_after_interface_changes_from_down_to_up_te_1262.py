import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


#@test(groups=["systemtest_vxoa_dhcp_failover", "datapath_dhcp_failover","test_dhcp_server_status_after_interface_changes_from_down_to_up_te_1262"])
pytestmark = [
    pytest.mark.test_dhcp_server_status_after_interface_changes_from_down_to_up_te_1262,
    pytest.mark.skip()
]

class TestDhcpServerStatusAfterInterfaceChangesFromDownToUp(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    VXOA-74467(test_dhcp_server_status_after_interface_changes_from_down_to_up_te_1262)
    Steps:
        1.Verify that no DHCP Config is present on the ecva
        2.Bring the lan0 interface Down
        3.Now Configure the DHCP Server on lan0 interface of the ecva & Verify that DHCP State is in "defunct" state
        4.Now Bring the lan0 interface Up again
        5. verify that the DHCP Server is re-spawned automatically & Status is not defunct

    author: Vikas
    Category/group:DHCP
    CFD: TE-1262 & VXOA-72912
    Supported version: 9.3.0+


    """

    def init(self):
        self.tg_names = ['tga']
        self.lan_ip=self.tb_params['ecva-lan0-ip']

    def test_dhcp_server_status_after_interface_changes_from_down_to_up_te_1262(self):
        self.step.genStep("Remove DHCP Config from ecva if present any")
        self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.lan_ip, gw=None, enable=False)
        self.step.genStep("Bring the lan0 interface down on Ecva")
        self.spsessions[0].execute("int lan0 shut")
        self.step.genInfo("Waiting for lan0 interface to go down")
        time.sleep(30)

        self.step.genStep("Configure the DHCP Server on lan0 interface of the Ecva")
        self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.tb_params['ecva-lan0-ip'],gw=None, enable=True)
        self.step.genInfo("Waiting for DHCP Server Config to get applied")
        time.sleep(30)

        self.step.genStep("Verify that DHCP Server status is gone to defunct")
        applianceCliToShell(self.spsessions[0])
        self.dhcp_server_status=self.spsessions[0].execute("ps -ef | grep dhcp")
        applianceShellToCli(self.spsessions[0])
        assert_true('defunct' in self.dhcp_server_status,"DHCP Server is not in defunct state even after the lan0 interface is down")

        self.step.genStep("Bring UP the lan0 interface of the ecva")
        self.spsessions[0].execute("no int lan0 shut")
        self.step.genInfo("Waiting for interface lan0 to come Up")
        time.sleep(30)

        self.step.genStep("Verify that DHCP Server is re-spawned automatically or not after bringing the interface lan0 UP")
        applianceCliToShell(self.spsessions[0])
        self.dhcp_server_status=self.spsessions[0].execute("ps -ef | grep dhcp")
        applianceShellToCli(self.spsessions[0])
        assert_true('defunct' not in self.dhcp_server_status,"Please check VXOA-72912 whether it is resolved or not, DHCP Server is in defunct state even after the lan0 interface is UP")


    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.step.genStep("Bring UP the lan0 interface of ecva")
            self.spsessions[0].execute('no int lan0 shut')

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)