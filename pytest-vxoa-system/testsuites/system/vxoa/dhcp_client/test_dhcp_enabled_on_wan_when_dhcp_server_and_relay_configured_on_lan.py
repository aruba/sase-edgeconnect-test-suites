import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.test_dhcp_enabled_on_wan_when_dhcp_server_and_relay_configured_on_lan
]
class TestDhcpClientEnabledOnWanWhenDHCPServerAndRelayConfiguredOnLan(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49902:Verify DHCP Client feature enabled on WAN when DHCP Server and Relay configured on LAN interfaces
    author: Roxanne
    scenario
    1. [tgb]----------LAN0[ECVB]WAN0---------eth2: [WANEM1]
       client              relay            server

    2.[tgb.21]---------LAN0.21[ECVB]
       client             server

    3.[tgb.22]---------LAN0.22[ECVB]
       client             server

    4.[ECVB]WAN0 ------eth2:[WANEM]
        client            server

    5.[ECVB]WAN0.10------eth2.10: [WANEM]
        client            server
    """
    def init(self):
        self.dhcpserver = [self.wm1_eth2]
        self.tgb_eth1 = self.tb_para["TG2_DPIP"]
        self.tgb_eth1_21 = (lab_credentials.get('ip_1476'))
        self.tgb_eth1_22 = (lab_credentials.get('ip_1568'))
        self.vxb_lan_vlan_21 = (lab_credentials.get('ip_1475'))
        self.vxb_lan_vlan_22 = (lab_credentials.get('ip_1567'))

    def test_dhcp_enabled_on_wan_when_dhcp_server_and_relay_configured_on_lan(self):
        # create multiple lan and wan sub-interfaces on appliance B
        # wan0.10, lan0.21, lan0.22
        self.configVlanSubInterfaces()


        # configure lan interface lan0 as dhcp relay pointing to server configured on wanem
        self.setupDHCPRelay(0, 0, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()
        # configure dhcp pools on wanem pc, start dhcp server
        # client: wan0, wan0.10, tgb
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0, self.vxb_wan0_vlan, self.tgb_eth1)
        # enable tgb dhcp interface
        self.enableDHCPInterfaceOnTG(tg=self.tgb, interfaceNO=1)

        self.step.genStep("Verify IP allocation on tgb eth1")
        self.verifyIPAllocationOnTG(tg=self.tgb, interfaceNO=1, ipaddr=self.tgb_eth1)

        # configure wan0 and wan0.10 as dhcp clients
        self.step.genStep("Configure wan0 and wan0.10 as dhcp clients on vxb")
        self.enableDHCPWithSecurityMode(self.spsessions[1], self.sps[1], 'wan0', 10, self.security_mode)
        time.sleep(60)

        self.step.genStep("Verify IP allocation on vxb wan0 and wan0.10")
        dhcp_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        dhcp_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan)

        # configure lan interfaces lan0.21, lan0.22 as dhcp servers, tgb eth1.21, eth1.22 as dhcp client
        self.setupDHCPServerOnLanInterfaces(interfaceNO=0)
        self.enableDHCPInterfaceOnTG(tg=self.tgb, interfaceNO=1.21)
        self.step.genStep("Verify IP allocation on tgb eth1.21")
        self.verifyIPAllocationOnTG(tg=self.tgb, interfaceNO=1.21, ipaddr=self.tgb_eth1_21)

        self.enableDHCPInterfaceOnTG(tg=self.tgb, interfaceNO=1.22)
        self.step.genStep("Verify IP allocation on tgb eth1.22")
        self.verifyIPAllocationOnTG(tg=self.tgb, interfaceNO=1.22, ipaddr=self.tgb_eth1_22)

        self.configLabelsOnSP()
        self.createOverlay()

        self.step.genStep("Send flows from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ['2401'], number=4)

        self.verifyFlow()

        # remove dhcp server and dhcp relay on lan0
        self.restoreDHCP()
        # verify wan ip is exist
        self.step.genStep("Verify that modification of DHCP Server/Relay on appliance does not remove the DHCP Client IP on WAN interfaces")
        assert_equal(self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0), dhcp_wan0_ip)
        assert_equal(self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan), dhcp_wan0_vlan_ip)

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_lan = [create_cmd[0].split()[2], create_cmd[1].split()[2]]
            route_name_wan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            # rtr1-lan0, rtr2-lan1, rtr3-wan0, rtr4-wan1
            lan_ips = [create_cmd[0].split()[4], create_cmd[1].split()[4]]
            wan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            for j in range(2):
                sess.execute("system router %s ip %s label %s" % (
                    route_name_lan[j], lan_ips[j], self.lan_labels[self.drive_data['lan_labels'][1]]))
            if i == 1:
                # system router rtr3 dhcp vlan 0 label mpls
                sess.execute("system router %s dhcp vlan 0 label %s" % (
                    route_name_wan[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            else:
                sess.execute("system router %s ip %s label %s" % (
                    route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))

            sess.execute("system router %s ip %s label %s" % (
                    route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            sess.execute("shaper outbound wan max-bandwidth 50000")
            sess.execute("shaper inbound wan max-bandwidth 50000")

    def __getTgMacAddress(self):
        response = self.tgs[1]["tgsess"].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth1")
        mac = re.findall(r'HWADDR="(.*)"', response)[0]
        self.step.genInfo("MAC: %s" % mac)
        return mac

    def configVlanSubInterfaces(self):
        self.step.genStep("Create WAN sub-interfaces with VLANs on Appliance.")
        # appliance B wan0: vlan 10
        self.spsessions[1].execute(
            "system router rtr3 ip %s /24 nexthop %s vlan 10" % (self.vxb_wan0_vlan, self.vxb_wan0_vlan_nexthp))
        # appliance B lan0: vlan 21, 22
        self.step.genStep("Create LAN sub-interfaces with VLANs on Appliance.")
        self.spsessions[1].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 21") % self.vxb_lan_vlan_21)
        self.spsessions[1].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 22") % self.vxb_lan_vlan_22)
        '''
        if self.beyond9010:
            self.seg_id=self.get_segment_id(segment="Default")
            self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[2], "lan0", self.seg_id)
        '''

    def setupDHCPServer(self, sess, ip_addr1, ip_addr2, ip_addr3):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        # offshore9, 10.19.206.1. <redacted-ip>, <redacted-ip>
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')), ntp=(lab_credentials.get('ip_0527')))
        prefix1 = re.findall(r'.*\.', ip_addr1)[0]
        subnet1 = '%s0' % prefix1
        range1_from = '%s10' % prefix1
        range1_to = '%s100' % prefix1
        broadcast_address1 = '%s255' % prefix1
        router1 = '%s1' % prefix1

        prefix2 = re.findall(r'.*\.', ip_addr2)[0]
        subnet2 = '%s0' % prefix2
        range2_from = '%s10' % prefix2
        range2_to = '%s100' % prefix2
        broadcast_address2 = '%s255' % prefix2
        router2 = '%s1' % prefix2

        prefix3 = re.findall(r'.*\.', ip_addr3)[0]
        subnet3 = '%s0' % prefix3
        range3_from = '%s10' % prefix3
        range3_to = '%s100' % prefix3
        broadcast_address3 = '%s255' % prefix3
        router3 = '%s1' % prefix3

        configure_content = (
                "ddns-update-style interim;\n"
                "ignore client-updates;\n"
                "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"  
                "}\n"                     
                "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
                "}\n"
                "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
                "}\n"
            % (
                    subnet1, dhcpConfiguration['dhcp_netmask'],
                    range1_from, range1_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address1, router1,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],

                    subnet2, dhcpConfiguration['dhcp_netmask'],
                    range2_from, range2_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address2, router2,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],

                    subnet3, dhcpConfiguration['dhcp_netmask'],
                    range3_from, range3_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address3, router3,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time']
                )
        )

        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")

    def restoreDHCP(self):
        self.step.genStep("Set dhcp relay on spb to none.")
        json_data = applianceGet(RestURL.DEPLOYMENT, other_app="yes")
        self.step.genInfo(json_data)
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["type"] = "none"
        json_data["modeIfs"][0]["applianceIPs"][1]["dhcpd"]["type"] = "none"
        json_data["modeIfs"][0]["applianceIPs"][2]["dhcpd"]["type"] = "none"
        appliancePost(RestURL.DEPLOYMENT, json_data, other_app="yes")

    def setupDHCPServerOnLanInterfaces(self, interfaceNO):
        self.step.genStep("Configure DHCP Server on Lan Interfaces")
        json_data = applianceGet(RestURL.DEPLOYMENT, other_app="yes")
        # interface lan0.21
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"]["type"] = "server"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"]["relay"] = {}

        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"]["server"]["prefix"] = (lab_credentials.get('ip_1474') + "/24")
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"]["server"]["ipStart"] = (lab_credentials.get('ip_1477'))
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"]["server"]["ipEnd"] = (lab_credentials.get('ip_1478'))
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"]["server"]["gw"] = [""]
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"]["server"]["dns"] = [(lab_credentials.get('ip_0385'))]
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"]["server"]["ntpd"] = [(lab_credentials.get('ip_0527'))]
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"]["server"]["maxLease"] = "360000"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["dhcpd"]["server"]["defaultLease"] = "360000"

        # interface lan0.22
        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"]["type"] = "server"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"]["relay"] = {}

        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"]["server"]["prefix"] = (lab_credentials.get('ip_1566') + "/24")
        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"]["server"]["ipStart"] = (lab_credentials.get('ip_1569'))
        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"]["server"]["ipEnd"] = (lab_credentials.get('ip_1570'))
        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"]["server"]["gw"] = [""]
        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"]["server"]["dns"] = [(lab_credentials.get('ip_0385'))]
        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"]["server"]["ntpd"] = [(lab_credentials.get('ip_0527'))]
        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"]["server"]["maxLease"] = "360000"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][2]["dhcpd"]["server"]["defaultLease"] = "360000"

        self.step.genInfo(json_data)
        appliancePost(RestURL.DEPLOYMENT, json_data, other_app="yes")

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            self.restoreInterfaces(self.spsessions, self.sps)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.stopDHCPServer(self.wanemsessions[0])
            self.restoreStaticInterfaceOnTG(tg=self.tgs[1], interfaceNO=1)
            self.restoreStaticInterfaceOnTG(tg=self.tgs[1], interfaceNO=1.21)
            self.restoreStaticInterfaceOnTG(tg=self.tgs[1], interfaceNO=1.22)
            self.removeMGMTRouteOnAppliance()
            list(map(lambda x: x.close(), self.spsessions))
            list(map(lambda x: x.close(), self.wanemsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)