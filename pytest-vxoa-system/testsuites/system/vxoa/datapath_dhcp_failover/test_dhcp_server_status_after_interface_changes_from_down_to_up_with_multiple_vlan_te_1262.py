import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


#@test(groups=["systemtest_vxoa_dhcp_failover", "datapath_dhcp_failover","test_dhcp_server_status_after_interface_changes_from_down_to_up_with_multiple_vlan_te_1262"])
pytestmark = [
    pytest.mark.test_dhcp_server_status_after_interface_changes_from_down_to_up_with_multiple_vlan_te_1262,
    pytest.mark.skip()
]
class TestDhcpServerStatusAfterInterfaceChangesFromDownToUpWithMultipleVlan(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    VXOA-74468 (test_dhcp_server_status_after_interface_changes_from_down_to_up_with_multiple_vlan_te_1262)
    Steps:
        1.Verify that no DHCP Config is present on the ecva
        2.Add vlan interface in the lan0 & Bring the lan0 interface Down
        3.Now Configure the DHCP Server on lan0 interface of the ecva & Verify that DHCP State is in "defunct" state
        4.Now Bring the lan0 interface Up again
        5.verify that the DHCP Server is re-spawned automatically & Status is not defunct

    author: Vikas
    Category/group:DHCP
    CFD: TE-1262 & VXOA-72912
    Supported version: 9.3.0+


    """

    def init(self):
        self.tg_names = ['tga']
        self.lan_ip=self.tb_params['ecva-lan0-ip']
        self.temp_ip_for_vlan=[(lab_credentials.get('ip_1662')),(lab_credentials.get('ip_1755'))]

    def test_dhcp_server_status_after_interface_changes_from_down_to_up_with_multiple_vlan_te_1262(self):
        self.step.genInfo("Saving Deployment data before adding a new interface For TearDown Use")
        self.deployment_data_b = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])

        self.step.genStep("Remove DHCP Config from ecva if present any")
        self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.lan_ip, gw=None, enable=False)
        time.sleep(20)
        self.step.genStep("Adding vlan interface on lan0")
        for i,x in zip(self.temp_ip_for_vlan,range(1,3)):
            self.spsessions[0].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s") % (i,x))

        self.step.genStep("Bring the lan0 interface down on Ecva")
        self.spsessions[0].execute("int lan0 shut")
        self.step.genInfo("Waiting for lan0 interface to go down")
        time.sleep(30)

        self.step.genStep("Configure the DHCP Server on lan0 interface of the Ecva")
        self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.tb_params['ecva-lan0-ip'],gw=None, enable=True)
        self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.temp_ip_for_vlan[0],
                                      gw=None, enable=True)
        self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.temp_ip_for_vlan[1],
                                      gw=None, enable=True)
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
        time.sleep(40)

        self.step.genStep("Verify that DHCP Server is re-spawned automatically or not after bringing the interface lan0 UP")
        applianceCliToShell(self.spsessions[0])
        self.dhcp_server_status=self.spsessions[0].execute("ps -ef | grep dhcp")
        applianceShellToCli(self.spsessions[0])
        assert_true('defunct' not in self.dhcp_server_status,"Please check VXOA-72912 whether it is resolved or not, DHCP Server is in defunct state even after the lan0 interface is UP")
    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            appliancePostBySp(RestURL.DEPLOYMENT, self.deployment_data_b, self.sps[0])
            time.sleep(30)
            self.step.genStep("Bring UP the lan0 interface of ecva")
            self.spsessions[0].execute('no int lan0 shut')

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)