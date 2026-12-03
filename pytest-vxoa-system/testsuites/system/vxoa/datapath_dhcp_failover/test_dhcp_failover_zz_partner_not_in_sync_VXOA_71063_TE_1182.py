import pytest
import re
import time
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


#@test(groups=["systemtest_vxoa_dhcp_failover", "datapath_dhcp_failover","test_dhcp_failover_partner_not_in_sync_te_1182"])
pytestmark = [
    pytest.mark.test_dhcp_failover_partner_not_in_sync_te_1182,
    pytest.mark.skip()
]

class TestDhcpFailoverPatnerNotInSync(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    VXOA-74249(test_dhcp_failover_partner_not_in_sync_te_1182)
    Steps:
        1. Change the interface name on ecva from lan0 to lan2
        2. Configure Vrrp on ecva and ecvc (ecva as master)
        3. Configure failover on ecva & ecvc (ecva as primary & ecvc as secondary)
        4. Remove the eth1 ipv4 address from the tga & request for dhcp ip from the server
        5. Verify the ip is assigned or not then bring down the lan2 int of ecva and again try to get ip from dhcp server
        6. Verify the Partner state in DHCP Failover State is not "unknown-state"

    author: Vikas
    Category/group:DHCP
    CFD: TE-1182 & VXOA-71063
    Supported version: 9.3.0+


    """

    def init(self):
        self.tg_names = ['tga']
        self.mclt = 60
        self.my_ip = self.tb_params['ecva-lan0-ip']
        self.peer_ip = self.tb_params['ecvc-lan0-ip']
        self.mac_address = self.drive_data['mac_address'][0]
        self.vrrp_ip=self.tb_params['VRRP_LAN_IP']
        self.ecva_cmds_setup = ['int lan0 shut', 'no int lan0 mac address']
        self.tg_cmd_list = ['ifconfig eth1 down 0', 'ifconfig eth1 up', 'dhclient eth1']
        self.ecva_cmds_restore = ['int lan2 shut', 'no int lan2 mac address']

    def test_dhcp_failover_partner_not_in_sync_te_1182(self):
        self.step.genInfo("Saving Deployment data before adding a new interface For TearDown Use")
        self.deployment_data_ecva = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])

        self.step.genStep("Change the lan0 interface with lan2 interface on the ecva appliance")
        for x in self.ecva_cmds_setup:
         self.spsessions[0].execute(x)

        self.step.genInfo("Get the available mac address")
        self.mac_address_rest=getGmsRestSession(GmsRestURL.INTERFACESTATE_NEPK % (self.ecva_ne))
        self.mac_address=self.mac_address_rest['availMACs'][0]
        self.spsessions[0].execute("int lan2 mac address "+self.mac_address)
        self.spsessions[0].execute("no int lan2 shut")
        self.spsessions[0].execute("write mem")
        self.rebootAppliances()

        self.step.genInfo("Change the interface name from lan0 to lan2 in deployment profile of ecva")
        self.deployment_data_updated=self.deployment_data_ecva
        self.deployment_data_updated['modeIfs'][0]['ifName']='lan2'
        appliancePostBySp(RestURL.DEPLOYMENT, self.deployment_data_updated, self.sps[0])
        self.step.genInfo("Waiting for Deployment Profile to get updated")
        time.sleep(60)

        self.step.genStep("Configure Vrrp on ecva(master) and ecvc ")
        self.config_vrrp(prio='130', vrrp_ip=self.vrrp_ip, sps=self.sps[0],interface="lan2")
        self.config_vrrp(prio='128', vrrp_ip=self.vrrp_ip, sps=self.sps[1], interface="lan0")
        self.step.genInfo("Waiting for VRRP config to get applied")
        time.sleep(60)

        self.step.genStep("Configure DHCP Failover on Ecva & Ecvc")
        self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan2', my_ip=self.my_ip,
                                        peer_ip=self.peer_ip, role='primary', enable=True, mclt=self.mclt)
        self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.peer_ip,
                                        peer_ip=self.my_ip, role='secondary', enable=True)
        self.step.genInfo("Waiting for Failover-Config to be applied")
        time.sleep(30)

        self.step.genStep("Try to get ip for eth1 int of tga from dhcp server")

        for x in self.tg_cmd_list:
            self.tgs[0]['tgsess'].execute(x)
        self.step.genInfo("Waiting for Ip to get assigned from dhcp server")
        time.sleep(30)
        self.step.genInfo("Verify if ip is assigned to eth1 or not")
        self.tg_int_data=self.tgs[0]['tgsess'].execute('ifconfig eth1')
        inet_regx=r'\binet\s+(\d{1,3}(?:\.\d{1,3}){3})'
        string_match = re.search(inet_regx,self.tg_int_data)
        if string_match != None:
            assert_true(string_match.group(1) != '', "Ip Address is not assigned")
        else:
            assert_true(False,"Ip is not assigned by DHCP Server")

        self.step.genStep("Bring down the lan2 interface of the ecva")
        self.spsessions[0].execute("int lan2 shut")
        self.step.genInfo("Waiting for interface lan2 to go down")
        time.sleep(40)

        self.step.genStep("Now try again to get ip from other dhcp server for tga")
        for x in self.tg_cmd_list:
            self.tgs[0]['tgsess'].execute(x)
        self.step.genInfo("Waiting for Ip to get assigned from dhcp server")
        time.sleep(30)

        self.step.genInfo("Verify if ip is assigned to eth1 or not")
        self.tg_int_data = self.tgs[0]['tgsess'].execute('ifconfig eth1')
        inet_regx = r'\binet\s+(\d{1,3}(?:\.\d{1,3}){3})'
        string_match = re.search(inet_regx, self.tg_int_data)
        if string_match != None:
            assert_true(string_match.group(1) != '', "Ip Address is not assigned")
        else:
            assert_true(False,"Ip is not assigned by DHCP Server")

        self.step.genStep("Verify Partner State")
        self.failover_state_data_ecva=getGmsRestSession(GmsRestURL.DHCPCONFIG_STATE_FAILOVER_NEPK % (self.ecva_ne))
        self.failover_state_data_ecvc=getGmsRestSession(GmsRestURL.DHCPCONFIG_STATE_FAILOVER_NEPK % (self.ecvc_ne))
        for x in self.failover_state_data_ecva:
            assert_true(self.failover_state_data_ecva[x]['partnerstate'] !='unknown-state',"Please check VXOA-71063 whether it is resolved or not,Partner State Status is not getting resolved")
        for x in self.failover_state_data_ecvc:
            assert_true(self.failover_state_data_ecvc[x]['partnerstate'] !='unknown-state',"Please check VXOA-71063 whether it is resolved or not,Partner State Status is not getting resolved")

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.my_ip,
                                            peer_ip=self.peer_ip, role='primary', enable=False, mclt=self.mclt)
            self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.peer_ip,
                                            peer_ip=self.my_ip, role='secondary', enable=False)
            time.sleep(30)
            self.step.genStep("Change the lan2 interface with lan0 interface on the ecva appliance")
            for x in self.ecva_cmds_restore:
                self.spsessions[0].execute(x)

            self.step.genInfo("Get the available mac address")
            self.mac_address_rest = getGmsRestSession(GmsRestURL.INTERFACESTATE_NEPK % (self.ecva_ne))
            self.mac_address = self.mac_address_rest['availMACs'][0]
            self.spsessions[0].execute("int lan0 mac address " + self.mac_address)
            self.spsessions[0].execute("no int lan0 shut")
            self.spsessions[0].execute("write mem")
            self.rebootAppliances()

            self.deployment_data_updated = self.deployment_data_ecva
            self.deployment_data_updated['modeIfs'][0]['ifName'] = 'lan0'
            appliancePostBySp(RestURL.DEPLOYMENT, self.deployment_data_updated, self.sps[0])

            self.step.genInfo("restore settings for tga")
            self.tg_restore_cmds=['ifconfig eth1 down 0', 'ifconfig eth1 up','ip addr add '+self.tb_params['tga-eth1']+'/24 dev eth1']
            for x in self.tg_restore_cmds:
             self.tgs[0]['tgsess'].execute(x)

            self.step.genStep("restore vrrp config")
            self.delete_vrrp(self.sps[0])
            self.delete_vrrp(self.sps[1])

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def config_vrrp(self, prio, vrrp_ip, sps,interface="lan0"):
        self.step.genStep("Configure vrrp on appliance")
        data_ecv = [{"id": 0,
                     "pkt_trace": False,
                     "adv_timer": 1,
                     "preempt": True,
                     "holddown": 10,
                     "groupId": "1",
                     "auth": lab_credentials.get('vrrp_auth'),
                     "desc": "",
                     "enable": "Up",
                     "priority": prio,
                     "version": 2,
                     "vipaddr": vrrp_ip,
                     "interface": interface,
                     "mode": "",
                     "master_transitions": "",
                     "masterip": "",
                     "uptime": "",
                     "vipowner": False,
                     "vmac": ""}]
        appliancePostBySp("vrrp", data_ecv, sp=sps)

    def delete_vrrp(self, sp):
        self.step.genInfo("Delete VRRP in {}".format(sp['name']))
        appliancePostBySp(RestURL.VRRP, data=[], sp=sp)