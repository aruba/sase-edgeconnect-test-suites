import lab_credentials
import pytest

import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp

pytestmark = [
    pytest.mark.dhcp_relay_with_suboptions,
    pytest.mark.test_16_dhcp_relay_with_common_dhcp_server_on_vlan_interface
]

class Test16DhcpRelayCommonDhcpServerOnVlanInterface(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):
    """
    Steps:
        1.Add a VLAN interface on TGA and also on appliance ECVA
        2.Change interface in management Services Section to that new VLAN interface
        3.Configure DHCP Relay on the VLAN interface with all suboptions and use append as policy under option 82
        4.Verify the IP assignment,renew & data packets with appropriate info

    author: vikas
    Category/group:DHCP Relay
    Feature: DHCP Relay
    CFD: ESW-110
    Supported version: 9.5.x

    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.tg_names = self.get_tgs(self.tb_components)
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.sps = ApMgmGlobals.getallAppliance()
        self.segment = self.drive_data['segment_used']
        self.interface_used=self.drive_data['interface'][1]
        self.mgmt_services_interface=self.drive_data['interface'][1]+".5"
        self.client_tg_hostname = self.drive_data['client_tg'][0]
        self.ecva_session = ApplianceSession(self.sps[0])
        self.ecvb_session = ApplianceSession(self.sps[1])
        self.filename= self.drive_data['filename'][0]
        self.policy_list=self.drive_data['policy_list']
        self.dhcp_relay_ip =(lab_credentials.get('ip_2083'))
        self.vlan_int_cmds_tg=["ip link add link eth1 name eth1.5 type vlan id 5","ip link set eth1.5 up","ip link del link eth1 name eth1.5 type vlan id 5"]
        self.vlan_int_cmds_appliance=[('system router rtr1 ip ' + lab_credentials.get('ip_2083') + ' /24 nexthop 0.0.0.0 vlan 5')]

    def test_16_dhcp_relay_with_common_dhcp_server_on_vlan_interface(self):
        self.step.genStep("Add a VLAN interface on the TGA")
        self.tga_sess=[]
        for i in self.tgs_info:
            if self.client_tg_hostname == i['name']:
                self.tga_sess=i['tgsess']
        self.step.genInfo(f"Commands executed {self.vlan_int_cmds_tg}")
        self.tga_sess.execute(self.vlan_int_cmds_tg[0])
        self.tga_sess.execute(self.vlan_int_cmds_tg[1])

        self.step.genStep("Add a VLAN interface on appliance ECVA")
        self.step.genInfo(f"Commands executed {self.vlan_int_cmds_appliance}")
        self.ecva_session.execute(self.vlan_int_cmds_appliance[0])

        self.step.genStep(f"Change the interface from any to {self.interface_used} in management services")
        self.ChangeInterfaceMgmtService(self.sps[0], self.mgmt_services_interface)
        time.sleep(10)
        self.step.genStep(f"Configure DHCP Relay with all sub-option with common dhcp server with {self.policy_list[0]} Policy")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.interface_data={self.interface_used:self.tb_para['WINDOWS-ETH1']}
        self.setupDHCPRelayWithSubOptions(json_data=json_data,interface=self.interface_data,appliance=self.sps[0],per_segment=False,option82=True,suboption1=True,suboption5=True,suboption10=True,suboption11=True,suboption151=True,suboption152=True,policy=self.policy_list[0],vlan=True)
        time.sleep(15)
        self.step.genStep(f"Send dhcp request from {self.client_tg_hostname} and get tcpdump")
        self.dhcp_discover_data=self.GetTcpdumpData(app_sess=self.ecvb_session,tg_sess=self.tga_sess,filename=self.filename,suboption11=True,interface_name="eth1.5",dhcp_relay_ip=self.dhcp_relay_ip)

        self.step.genStep("Verify that suboptions are present in tcpdump data or not")
        self.VerifySubOption(suboption1=True,suboption5=True,suboption10=True,suboption11=True,suboption151=True,suboption152=True,tcpdump_data=self.dhcp_discover_data)

    def tearDown(self):
        self.step.genStep("Remove the config")
        self.step.genStep(f"Remove VLAN interface from TGA {self.vlan_int_cmds_tg[2]}")
        self.tga_sess.execute(self.vlan_int_cmds_tg[2])

        self.step.genStep("Remove VLAN interface from the appliance")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        if json_data['modeIfs'][0]['applianceIPs'][1] :
            json_data['modeIfs'][0]['applianceIPs'].pop(1)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        self.step.genInfo(ret)
        self.ChangeInterfaceMgmtService(self.sps[0], self.drive_data['interface'][0])
        self.ReleaseDHCPip(self.tga_sess,interface_name="eth1.5")