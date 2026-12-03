import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.test_tc01_client_non_default_relay_server_default_vrf,
    pytest.mark.dhcp_relay_on_vrf,
    pytest.mark.vrf_relay
]
class TestDhcpRelayAllocation(SystemVxoaDhcpRelayVrfTemp, TestCase):

    """
        VXOA-59667: Verify relay functionality with client and server on default and non-default VRF
        author: <redacted>
    """

    def init(self):
        self.interfaceNO = [0, 1, 2]
        self.interfaceName = ["eth1", "eth2"]
        self.lanInterfaceNO = ['0','1']
        self.lanInterfaceName = ["lan0", "lan1"]
        self.tgInterface = 1
        self.lease = 3600
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.lanVlanId = 0
        self.reboot_required = False
        self.dhcpclient = self.tgs[1]
        self.dhcprelay = self.sps[1]
        self.dhcpserver = self.tgs[0]
        self.client_mac = self.getTgMacAddress(tg=self.dhcpclient, intf = self.interfaceName[0])
        self.dhcpserverip = self.getTgIpAddress(tg = self.dhcpserver, intf = self.interfaceName[0])
        self.relayip = self.sp2lan1
        self.policy =['append']
        self.vxb_wan0 = self.sp2wan0
        self.vxb_lan0 = self.sp2lan0
        self.prefix = ".0/24"

        self.configOverlay()
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcprelay)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        # add route on tgb
        self.server_ip_subnet = '.'.join(re.split(r'\.', self.dhcpserverip)[0:3]) + self.prefix
        self.relay_ip_subnet = '.'.join(re.split(r'\.', self.sp2lan1)[0:3]) + self.prefix
        self.client_ip_subnet = '.'.join(re.split(r'\.', self.sp2lan0)[0:3]) + self.prefix
        self.beyond9500 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0439')))
        self.master = compareApplianceVersion(self.spsessions[0], ('0.0.0.0'))
        assert_true(self.beyond9030,"Feature not supported in this version, exiting")
        #sys.exit("Feature not supported in this version, exiting")

    def test_tc01(self):

        #Get orig_json_data before entering into testcase
        self.orig_interfacecontent = self.dhcpclient['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName[1]).splitlines()


        self.step.genInfo("===========================================================================")
        self.step.genStep("TC1: Server in VRFX-Green, relay in VRFY-Red,and client in VRFZ-Yellow")
        self.step.genInfo("===========================================================================")

        # Update the VRF segments as per the testcase requirements
        self.Update_vrf_deployment(self.sps[0], "lan0", self.greenSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.redSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan1", self.yellowSeg_id)

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcprelay)
        self.setupDHCPRelay(json_data, interfaceNO=self.interfaceNO[0] , dhcpserver=self.dhcpserverip, policy=self.policy[0], dhcprelay=self.dhcprelay )
        self.verifyDHCPRelayConfigurationByCLI(dhcprelay=self.dhcprelay)

        self.setupDHCPServer(sess= self.dhcpserver['tgsess'],ip_addr1=self.tga_eth1, ip_addr2=self.tgb_eth1)

        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.dhcprelay)
        mgmt_json_data['dhcrelay']['srcinf'] = self.lanInterfaceName[1]
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.dhcprelay)

        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Green", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Yellow", dst_segment="Green", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Green", dst_segment="Yellow", dst_ip=self.relay_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Green", dst_segment="Red", dst_ip=self.client_ip_subnet, priority="20001")

        # self.addIntersegment_DNAT(src_segment="Red", dst_segment="Yellow", dst_ip=self.relay_ip_subnet)
        # self.addIntersegment_DNAT(src_segment="Yellow", dst_segment="Green", dst_ip=self.client_ip_subnet)

        self.delroute = self.dhcpclient['tgsess'].execute("ip route del %s"%self.server_ip_subnet)
        self.addroute = self.dhcpclient['tgsess'].execute(
            "ip route add %s via %s dev %s"%(self.server_ip_subnet,self.sp2lan1,self.interfaceName[1]))
        self.delroute = self.dhcpserver['tgsess'].execute("ip route del %s" % self.relay_ip_subnet)
        self.addroute = self.dhcpserver['tgsess'].execute(
            "ip route add %s via %s dev %s" % (self.relay_ip_subnet, self.sp1lan0, self.interfaceName[0]))

        time.sleep(60)

        # enable tgb dhcp interface
        self.enableDHCPInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[1])
        # initiate discover message
        self.dhcpclient['tgsess'].execute("ifdown %s"%self.interfaceName[0])
        time.sleep(5)
        self.dhcpclient['tgsess'].execute("ifup %s"%self.interfaceName[0])
        self.dhcpclient_dhcp_ip = self.getInterfaceIp(interfaceName=self.interfaceName[0], session=self.dhcpclient['tgsess'])

        clients = self.verifyRelayFunctionalityOnClient(interfaceName=self.interfaceName[0],client_mac= self.client_mac)
        self.step.genStep("Following ip are assigned from the server pool")
        self.step.genInfo(clients)
        self.verifyDHCPStatusOnServer(self.dhcpserver['tgsess'], clients)

        #self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=1, sessioninterface="lan0")
        self.verifyFlow1(self.relayip, self.dhcpserverip, port1=67, port2=67, sp=self.dhcprelay,
                         appExp='Bootp-dhcp')
        #
        time.sleep(100)
        self.step.genStep("Verify renew request from client to server")
        for client in clients:
            self.verifyFlow1(self.dhcpclient_dhcp_ip, self.dhcpserverip, port1=68, port2=67, sp=self.dhcprelay,
                         appExp='Bootp-dhcp')

        self.deleteIntersegment_DNAT(segment="Red")
        self.deleteIntersegment_DNAT(segment="Green")
        self.deleteIntersegment_DNAT(segment="Yellow")
        time.sleep(60)


    def test_tc02(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC2: Server and relay in default segment and client in non-default segment - Red")
        self.step.genInfo("===========================================================================")

        self.Update_vrf_deployment(self.sps[0], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.redSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan1", self.DefaultSeg_id)

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcprelay)
        self.setupDHCPRelay(json_data, interfaceNO=self.interfaceNO[0], dhcpserver=self.dhcpserverip, policy=self.policy[0], dhcprelay=self.dhcprelay )
        self.verifyDHCPRelayConfigurationByCLI(dhcprelay=self.dhcprelay)
        #
        self.setupDHCPServer(sess=self.dhcpserver['tgsess'],ip_addr1=self.tga_eth1, ip_addr2=self.tgb_eth1)

        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.dhcprelay)
        mgmt_json_data['dhcrelay']['srcinf'] = self.lanInterfaceName[1]
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.dhcprelay)

        # add route on tgb
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Default", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Red", dst_ip=self.client_ip_subnet)
        time.sleep(60)
        # enable tgb dhcp interface
        self.enableDHCPInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[1])
        # initiate discover message
        self.dhcpclient['tgsess'].execute("ifdown %s"%self.interfaceName[0])
        time.sleep(5)
        self.dhcpclient['tgsess'].execute("ifup %s"%self.interfaceName[0])
        self.dhcpclient_dhcp_ip = self.getInterfaceIp(interfaceName=self.interfaceName[0], session=self.dhcpclient['tgsess'])


        clients = self.verifyRelayFunctionalityOnClient(interfaceName=self.interfaceName[0],client_mac= self.client_mac)
        self.step.genStep("Following ip are assigned from the server pool")
        self.step.genInfo(clients)
        self.verifyDHCPStatusOnServer(self.dhcpserver['tgsess'], clients)

        #self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=1, sessioninterface="lan0")
        self.verifyFlow1(self.relayip, self.dhcpserverip, port1=67, port2=67, sp=self.dhcprelay,
                         appExp='Bootp-dhcp')
        #
        '''
        time.sleep(100)
        for client in clients:
            self.verifyFlow1(self.dhcpclient_dhcp_ip, self.dhcpserverip, port1=68, port2=67, sp=self.dhcprelay,
                         appExp='Bootp-dhcp')
        '''
        self.deleteIntersegment_DNAT(segment="Red")
        self.deleteIntersegment_DNAT(segment="Default")
        time.sleep(60)

    def test_tc03(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC3: Client in VRFX - Red and relay in default VRF, Server in VRFX - Green")
        self.step.genInfo("===========================================================================")

        self.Update_vrf_deployment(self.sps[0], "lan0", self.greenSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.redSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan1", self.DefaultSeg_id)

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcprelay)
        self.setupDHCPRelay(json_data, interfaceNO=self.interfaceNO[0], dhcpserver=self.dhcpserverip,
                            policy=self.policy[0], dhcprelay=self.dhcprelay)
        self.verifyDHCPRelayConfigurationByCLI(dhcprelay=self.dhcprelay)
        #
        self.setupDHCPServer(sess=self.dhcpserver['tgsess'], ip_addr1=self.tga_eth1, ip_addr2=self.tgb_eth1)

        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.dhcprelay)
        mgmt_json_data['dhcrelay']['srcinf'] = self.lanInterfaceName[1]
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.dhcprelay)

        # add route on tgb

        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Green", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Green", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Green", dst_segment="Default", dst_ip=self.relay_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Green", dst_segment="Red", dst_ip=self.client_ip_subnet, priority="20001")
        time.sleep(60)
        # enable tgb dhcp interface
        self.enableDHCPInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[1])
        # initiate discover message
        self.dhcpclient['tgsess'].execute("ifdown %s" % self.interfaceName[0])
        time.sleep(5)
        self.dhcpclient['tgsess'].execute("ifup %s" % self.interfaceName[0])
        self.dhcpclient_dhcp_ip = self.getInterfaceIp(interfaceName=self.interfaceName[0],
                                                      session=self.dhcpclient['tgsess'])

        clients = self.verifyRelayFunctionalityOnClient(interfaceName=self.interfaceName[0], client_mac=self.client_mac)
        self.step.genStep("Following ip are assigned from the server pool")
        self.step.genInfo(clients)
        self.verifyDHCPStatusOnServer(self.dhcpserver['tgsess'], clients)

        # self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=1, sessioninterface="lan0")
        #self.verifyFlow1(self.relayip, self.dhcpserverip, port1=67, port2=67, sp=self.dhcprelay,
        #                 appExp='Bootp-dhcp')
        #
        '''
        time.sleep(100)
        for client in clients:
            self.verifyFlow1(self.dhcpclient_dhcp_ip, self.dhcpserverip, port1=68, port2=67, sp=self.dhcprelay,
                             appExp='Bootp-dhcp')
        '''
        self.deleteIntersegment_DNAT(segment="Red")
        self.deleteIntersegment_DNAT(segment="Green")
        self.deleteIntersegment_DNAT(segment="Default")
        time.sleep(60)

    def test_tc04(self):
        self.step.genInfo("===========================================================================")
        self.step.genStep("TC4: Client in VRFX - Red and relay in default VRF, Server in VRFX - Red")
        self.step.genInfo("===========================================================================")

        self.Update_vrf_deployment(self.sps[0], "lan0", self.redSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.redSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan1", self.DefaultSeg_id)

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcprelay)
        self.setupDHCPRelay(json_data, interfaceNO=self.interfaceNO[0], dhcpserver=self.dhcpserverip,
                            policy=self.policy[0], dhcprelay=self.dhcprelay)
        self.verifyDHCPRelayConfigurationByCLI(dhcprelay=self.dhcprelay)
        #
        self.setupDHCPServer(sess=self.dhcpserver['tgsess'], ip_addr1=self.tga_eth1, ip_addr2=self.tgb_eth1)

        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.dhcprelay)
        mgmt_json_data['dhcrelay']['srcinf'] = self.lanInterfaceName[1]
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.dhcprelay)

        # add route on tgb

        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Red", dst_ip=self.server_ip_subnet)
        #self.addIntersegment_DNAT(src_segment="Default", dst_segment="Red", dst_ip=self.client_ip_subnet,priority="20001")
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Default", dst_ip=self.relay_ip_subnet)
        time.sleep(60)

        # enable tgb dhcp interface
        self.enableDHCPInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[1])
        # initiate discover message
        self.dhcpclient['tgsess'].execute("ifdown %s" % self.interfaceName[0])
        time.sleep(5)
        self.dhcpclient['tgsess'].execute("ifup %s" % self.interfaceName[0])
        self.dhcpclient_dhcp_ip = self.getInterfaceIp(interfaceName=self.interfaceName[0],
                                                      session=self.dhcpclient['tgsess'])

        clients = self.verifyRelayFunctionalityOnClient(interfaceName=self.interfaceName[0], client_mac=self.client_mac)
        self.step.genStep("Following ip are assigned from the server pool")
        self.step.genInfo(clients)
        self.verifyDHCPStatusOnServer(self.dhcpserver['tgsess'], clients)

        # self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=1, sessioninterface="lan0")
        self.verifyFlow1(self.relayip, self.dhcpserverip, port1=67, port2=67, sp=self.dhcprelay,
                         appExp='Bootp-dhcp')
        #
        '''
        time.sleep(100)
        for client in clients:
            self.verifyFlow1(self.dhcpclient_dhcp_ip, self.dhcpserverip, port1=68, port2=67, sp=self.dhcprelay,
                             appExp='Bootp-dhcp')
        '''
        self.deleteIntersegment_DNAT(segment="Red")
        self.deleteIntersegment_DNAT(segment="Default")
        time.sleep(60)

    def test_tc05(self):
        self.step.genInfo("===========================================================================")
        self.step.genStep("TC5: Client in default VRF and relay in VRFX - Yellow, Server in VRFX - Green")
        self.step.genInfo("===========================================================================")

        self.Update_vrf_deployment(self.sps[0], "lan0", self.greenSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan1", self.yellowSeg_id)

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcprelay)
        self.setupDHCPRelay(json_data, interfaceNO=self.interfaceNO[0], dhcpserver=self.dhcpserverip,
                            policy=self.policy[0], dhcprelay=self.dhcprelay)
        self.verifyDHCPRelayConfigurationByCLI(dhcprelay=self.dhcprelay)
        #
        self.setupDHCPServer(sess=self.dhcpserver['tgsess'], ip_addr1=self.tga_eth1, ip_addr2=self.tgb_eth1)

        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.dhcprelay)
        mgmt_json_data['dhcrelay']['srcinf'] = self.lanInterfaceName[1]
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.dhcprelay)

        # add route on tgb

        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Green", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Green", dst_segment="Yellow", dst_ip=self.relay_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Yellow", dst_segment="Green", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Green", dst_segment="Default", dst_ip=self.client_ip_subnet, priority= "20001")
        time.sleep(60)
        # self.addIntersegment_DNAT(src_segment="Green", dst_segment="Red", dst_ip="<redacted-ip>/24", priority="20001")

        # enable tgb dhcp interface
        self.enableDHCPInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[1])
        # initiate discover message
        self.dhcpclient['tgsess'].execute("ifdown %s" % self.interfaceName[0])
        time.sleep(5)
        self.dhcpclient['tgsess'].execute("ifup %s" % self.interfaceName[0])
        self.dhcpclient_dhcp_ip = self.getInterfaceIp(interfaceName=self.interfaceName[0],
                                                      session=self.dhcpclient['tgsess'])

        clients = self.verifyRelayFunctionalityOnClient(interfaceName=self.interfaceName[0], client_mac=self.client_mac)
        self.step.genStep("Following ip are assigned from the server pool")
        self.step.genInfo(clients)
        self.verifyDHCPStatusOnServer(self.dhcpserver['tgsess'], clients)

        # self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=1, sessioninterface="lan0")
        #self.verifyFlow1(self.relayip, self.dhcpserverip, port1=67, port2=67, sp=self.dhcprelay,
        #                 appExp='Bootp-dhcp')
        #
        '''
        time.sleep(100)
        for client in clients:
            self.verifyFlow1(self.dhcpclient_dhcp_ip, self.dhcpserverip, port1=68, port2=67, sp=self.dhcprelay,
                             appExp='Bootp-dhcp')
        '''
        self.deleteIntersegment_DNAT(segment="Default")
        self.deleteIntersegment_DNAT(segment="Green")
        self.deleteIntersegment_DNAT(segment="Yellow")
        time.sleep(60)

    def test_tc06(self):
        self.step.genInfo("=====================================================================")
        self.step.genStep("TC6: Client in VRFX- Red and relay in VRFY - Yellow, Server in default VRF")
        self.step.genInfo("=====================================================================")

        self.Update_vrf_deployment(self.sps[0], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.redSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan1", self.yellowSeg_id)

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcprelay)
        self.setupDHCPRelay(json_data, interfaceNO=self.interfaceNO[0], dhcpserver=self.dhcpserverip,
                            policy=self.policy[0], dhcprelay=self.dhcprelay)
        self.verifyDHCPRelayConfigurationByCLI(dhcprelay=self.dhcprelay)
        #
        self.setupDHCPServer(sess=self.dhcpserver['tgsess'], ip_addr1=self.tga_eth1, ip_addr2=self.tgb_eth1)

        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.dhcprelay)
        mgmt_json_data['dhcrelay']['srcinf'] = self.lanInterfaceName[1]
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.dhcprelay)

        # add route on tgb

        self.addIntersegment_DNAT(src_segment="Yellow", dst_segment="Default", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Yellow", dst_ip=self.relay_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Default", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Red", dst_ip=self.client_ip_subnet, priority="20001")
        time.sleep(60)
        # self.addIntersegment_DNAT(src_segment="Green", dst_segment="Red", dst_ip="<redacted-ip>/24", priority="20001")


        # enable tgb dhcp interface
        self.enableDHCPInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[1])
        # initiate discover message
        self.dhcpclient['tgsess'].execute("ifdown %s" % self.interfaceName[0])
        time.sleep(5)
        self.dhcpclient['tgsess'].execute("ifup %s" % self.interfaceName[0])
        self.dhcpclient_dhcp_ip = self.getInterfaceIp(interfaceName=self.interfaceName[0],
                                                      session=self.dhcpclient['tgsess'])

        clients = self.verifyRelayFunctionalityOnClient(interfaceName=self.interfaceName[0], client_mac=self.client_mac)
        self.step.genStep("Following ip are assigned from the server pool")
        self.step.genInfo(clients)
        self.verifyDHCPStatusOnServer(self.dhcpserver['tgsess'], clients)

        # self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=1, sessioninterface="lan0")
        self.verifyFlow1(self.relayip, self.dhcpserverip, port1=67, port2=67, sp=self.dhcprelay,
                         appExp='Bootp-dhcp')
        #
        '''
        time.sleep(100)
        for client in clients:
            self.verifyFlow1(self.dhcpclient_dhcp_ip, self.dhcpserverip, port1=68, port2=67, sp=self.dhcprelay,
                             appExp='Bootp-dhcp')
        '''
        self.restoreStaticInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[1])
        self.deleteIntersegment_DNAT(segment="Red")
        self.deleteIntersegment_DNAT(segment="Default")
        self.deleteIntersegment_DNAT(segment="Yellow")
        time.sleep(60)

    def test_tc07(self):
        self.step.genInfo("=======================================================================================================")
        self.step.genStep("TC7: Client and relay in default VRF, Server in VRFX - Green all are on lan side of the same appliance")
        self.step.genInfo("=======================================================================================================")
        
        self.dhcpclient = self.tga2
        self.client_mac = self.getTgMacAddress(tg=self.dhcpclient, intf=self.tga2_eth_name[1])
        self.dhcprelay = self.sps[0]

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcprelay)
        self.orig_deploymentjson = copy.deepcopy(json_data)

        self.Update_vrf_deployment(self.sps[0], "lan0", self.greenSeg_id)
        self.Update_vrf_deployment(self.sps[0], "lan1", self.DefaultSeg_id)

        
        self.setupDHCPRelay(json_data, interfaceNO=self.interfaceNO[1], dhcpserver=self.dhcpserverip,
                            policy=self.policy[0], dhcprelay=self.dhcprelay)
        self.verifyDHCPRelayConfigurationByCLI(dhcprelay=self.dhcprelay, session_no = 0)
        #
        self.setupDHCPServer(sess=self.dhcpserver['tgsess'], ip_addr1=self.tga_eth1, ip_addr2=self.tga2_eth2)

        mgmt_json_data = applianceGet(RestURL.MANAGEMENT_SERVICES)
        mgmt_json_data['dhcrelay']['srcinf'] = "wan0"
        time.sleep(10)
        ret = appliancePost(RestURL.MANAGEMENT_SERVICES, mgmt_json_data)

        self.relayip = self.sp1wan0
        self.wan0_subnet_ip = '.'.join(re.split(r'\.', self.sp1wan0)[0:3]) + self.prefix
        self.lan1_subnet_ip = '.'.join(re.split(r'\.', self.sp1lan1)[0:3]) + self.prefix
        # add route on tgb

        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Green", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Green", dst_segment="Default", dst_ip=self.lan1_subnet_ip)
        self.addIntersegment_DNAT(src_segment="Green", dst_segment="Default", dst_ip=self.wan0_subnet_ip,priority="20001")
        time.sleep(60)
        # self.addIntersegment_DNAT(src_segment="Green", dst_segment="Red", dst_ip="<redacted-ip>/24", priority="20001")

        # enable tgb dhcp interface
        self.enableDHCPInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[2])
        # initiate discover message
        self.dhcpclient['tgsess'].execute("ifdown %s" % self.tga2_eth_name[1])
        time.sleep(5)
        self.dhcpclient['tgsess'].execute("ifup %s" % self.tga2_eth_name[1])
        self.dhcpclient_dhcp_ip = self.getInterfaceIp(interfaceName=self.tga2_eth_name[1],
                                                      session=self.dhcpclient['tgsess'])

        clients = self.verifyRelayFunctionalityOnClient(interfaceName=self.tga2_eth_name[1], client_mac=self.client_mac)
        self.step.genStep("Following ip are assigned from the server pool")
        self.step.genInfo(clients)
        self.verifyDHCPStatusOnServer(self.dhcpserver['tgsess'], clients)

        # self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=1, sessioninterface="lan0")
        time.sleep(20)
        self.verifyFlow1(self.relayip, self.dhcpserverip, port1=67, port2=67, sp=self.dhcprelay,
                         appExp='Bootp-dhcp')
        #

        time.sleep(60)
        relase_ip = self.verifyRelayFunctionalityOnClient(interfaceName=self.tga2_eth_name[1], client_mac=self.client_mac, release_req = True)

        #self.verifyFlow1(self.relayip, self.dhcpserverip, port1=67, port2=67, sp=self.dhcprelay,
        #                 appExp='Bootp-dhcp')


        self.deleteIntersegment_DNAT(segment="Green")
        self.deleteIntersegment_DNAT(segment="Default")
        time.sleep(60)

        self.delroute = self.dhcpclient['tgsess'].execute("ip route del %s" % self.server_ip_subnet)
        self.addroute = self.dhcpclient['tgsess'].execute(
            "ip route add %s via %s dev %s" % (self.server_ip_subnet, self.sp2lan0, self.interfaceName[0]))

        self.delroute = self.dhcpserver['tgsess'].execute("ip route del %s" % self.relay_ip_subnet)
        self.addroute = self.dhcpserver['tgsess'].execute(
            "ip route add %s via %s dev %s" % (self.relay_ip_subnet, self.sp1lan1, self.interfaceName[1]))

    
    def test_tc08(self):
        self.step.genInfo("=======================================================================================================")
        self.step.genStep("TC8: Client in VRFX -Red, relay in default VRF, Server in VRFY - Green all are on lan side of the same appliance")
        self.step.genInfo("=======================================================================================================")
        
        self.dhcpclient = self.tga2
        self.client_mac = self.getTgMacAddress(tg=self.dhcpclient, intf=self.tga2_eth_name[1])
        self.dhcprelay = self.sps[0]

        json_data = applianceGetBySp(RestURL.DEPLOYMENT,self.dhcprelay)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        
        self.Update_vrf_deployment(self.sps[0], "lan0", self.greenSeg_id)
        self.Update_vrf_deployment(self.sps[0], "lan1", self.redSeg_id)

        
        self.setupDHCPRelay(json_data, interfaceNO=self.interfaceNO[1], dhcpserver=self.dhcpserverip,
                            policy=self.policy[0], dhcprelay=self.dhcprelay)
        self.verifyDHCPRelayConfigurationByCLI(dhcprelay=self.dhcprelay, session_no=0)
        #
        self.setupDHCPServer(sess=self.dhcpserver['tgsess'], ip_addr1=self.tga_eth1, ip_addr2=self.tga2_eth2)

        mgmt_json_data = applianceGet(RestURL.MANAGEMENT_SERVICES)
        mgmt_json_data['dhcrelay']['srcinf'] = "wan0"
        time.sleep(10)
        ret = appliancePost(RestURL.MANAGEMENT_SERVICES, mgmt_json_data)

        self.relayip = self.sp1wan0
        self.wan0_subnet_ip = '.'.join(re.split(r'\.', self.sp1wan0)[0:3]) + self.prefix
        self.lan1_subnet_ip = '.'.join(re.split(r'\.', self.sp1lan1)[0:3]) + self.prefix

        # add route on tgb

        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Green", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Green", dst_ip=self.server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Green", dst_segment="Red", dst_ip=self.lan1_subnet_ip)
        self.addIntersegment_DNAT(src_segment="Green", dst_segment="Default", dst_ip=self.wan0_subnet_ip, priority="20001")
        time.sleep(60)
        # self.addIntersegment_DNAT(src_segment="Green", dst_segment="Red", dst_ip="<redacted-ip>/24", priority="20001")


        # enable tgb dhcp interface
        self.enableDHCPInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[2])
        # initiate discover message
        self.dhcpclient['tgsess'].execute("ifdown %s" % self.tga2_eth_name[1])
        time.sleep(5)
        self.dhcpclient['tgsess'].execute("ifup %s" % self.tga2_eth_name[1])
        self.dhcpclient_dhcp_ip = self.getInterfaceIp(interfaceName=self.tga2_eth_name[1],
                                                      session=self.dhcpclient['tgsess'])

        clients = self.verifyRelayFunctionalityOnClient(interfaceName=self.tga2_eth_name[1], client_mac=self.client_mac)
        self.step.genStep("Following ip are assigned from the server pool")
        self.step.genInfo(clients)
        self.verifyDHCPStatusOnServer(self.dhcpserver['tgsess'], clients)

        # self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=1, sessioninterface="lan0")
        self.verifyFlow1(self.relayip, self.dhcpserverip, port1=67, port2=67, sp=self.dhcprelay,
                         appExp='Bootp-dhcp')
        #
        time.sleep(60)
        release_ip = self.verifyRelayFunctionalityOnClient(interfaceName=self.tga2_eth_name[1],
                                                          client_mac=self.client_mac, release_req=True)

        #self.verifyFlow1(self.relayip, self.dhcpserverip, port1=67, port2=67, sp=self.dhcprelay,
        #                 appExp='Bootp-dhcp')
        self.deleteIntersegment_DNAT(segment="Red")
        self.deleteIntersegment_DNAT(segment="Green")
        self.deleteIntersegment_DNAT(segment="Default")
        time.sleep(60)
        self.stopDHCPServer(self.dhcpserver['tgsess'])
        self.restoreStaticInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[2])
        self.restoreDeployment()


    def verifyRelayFunctionalityOnClient(self,client_mac,interfaceName="eth1", release_req = False):
        # verify discover, offer, request, ack
        if release_req:
            self.step.genStep("From the LAN client initiate DHCP Discover message")
            dhcp_message = self.dhcpclient["tgsess"].execute(
                "/root/dhtest-master/dhtest -i %s -m  %s -r" % (interfaceName, client_mac))
            self.step.genInfo(dhcp_message)
            assert_true("DHCP release sent" in dhcp_message)
            assert_true(client_mac in dhcp_message)
            return True
        else:
            self.step.genStep("From the LAN client initiate DHCP Discover message")
            dhcp_message = self.dhcpclient["tgsess"].execute("/root/dhtest-master/dhtest -i %s -m  %s" %(interfaceName, client_mac))
            self.step.genInfo(dhcp_message)
            """
                DHCP discover sent	 - Client MAC : 00:0c:29:7a:c1:75
                DHCP offer received	 - Offered IP : <redacted-ip>
                DHCP request sent	 - Client MAC : 00:0c:29:7a:c1:75
                DHCP ack received	 - Acquired IP: <redacted-ip>
            """

            assert_true("DHCP discover sent" in dhcp_message)
            assert_true("DHCP offer received" in dhcp_message)
            assert_true("DHCP request sent" in dhcp_message)
            assert_true("DHCP ack received" in dhcp_message)
            client_mac = []
            acquired_ip = []
            for line in dhcp_message.splitlines():
                mac = re.search(r'discover sent\t - Client MAC : (.*)', line)
                if mac:
                    client_mac.append(mac.group(1))
                ip = re.search(r'Acquired IP: (.*)', line)
                if ip:
                    acquired_ip.append(ip.group(1))
            clients = list(zip(acquired_ip, client_mac))
            return clients


    def verifyDHCPStatusOnServer(self, sess, clients):
        self.step.genStep("Verify DHCP status on server")
        #dhcp_message = sess.execute("service dhcpd status")  # offshore8
        dhcp_message = sess.execute("grep -r 'DHCPDISCOVER from' /var/log/messages -1 | tail -2")
        self.step.genInfo(dhcp_message)
        time.sleep(10)
        for client in clients:
            assert_true("DHCPDISCOVER from %s" % client[1] in dhcp_message)
            #assert_true("DHCPOFFER on %s to %s" % (client[0], client[1]) in dhcp_message)

    def teardown(self):
        self.restoreDeployment()


    def restoreDeployment(self):
        self.stopDHCPServer(self.dhcpserver['tgsess'])
        self.restoreStaticInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[1])
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, self.orig_deploymentjson, self.dhcprelay)
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        #self.step.genInfo(json_data)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.dhcprelay)
        self.step.genInfo(ret)
        #self.vrf_init()
        #self.delete_segments()