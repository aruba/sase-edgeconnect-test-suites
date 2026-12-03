import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import os

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.dhcp_client_compact_reg,
    pytest.mark.test_01_cfd_vxoa_56752_EC_reboot_with_wan_vlan_dhcp_intf
]
class test01CfdVxoa56752ECRebootWithWanVlanDhcpIntf(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-56752: EC-US in reboot loop after adding wan vlan interface and rebooting appliance.
    TE-838 Edge connect in reboot loop after adding WAN VLAN interface and rebooting appliance (VXOA-56752)
    author: Pavan
    Supported version : <redacted-ip>+

    Topology:

    WANEM-1 [DHCP SERVER] eth2,eth2.10 -------------------- wan0,wan0.10 ECVB

    Steps:

    1.) Enable DHCP client on WAN0 and WAN1 untagged/main interface.

    2.) Verify that WAN0 interface has the IP address allocated and WAN1 interface will keep trying to acquire DHCP IP address.

    3.) Save and reboot the appliance and verify step2.

    4.) Add tagged WAN0, WAN1 interface using the reference commands mentioned in the parent bug OR this can be done using the UI page aswel.
            Added wan vlan interface
                system router rtr1 dhcp vlan 3 inbound-max-bw 10000
                system router rtr1 dhcp vlan 3 label 93
                system router rtr1 dhcp vlan 3 outbound-max-bw 4000
                system router rtr1 dhcp vlan 3 security-mode 3
                system router rtr1 dhcp vlan 3 segment 0
                system router rtr1 dhcp vlan 3 target-in-thres 95.000000000
                system router rtr1 dhcp vlan 3 target-out-thres 95.000000000
                system router rtr1 dhcp vlan 3 zone 12

            Updated firewall security zone
                system router rtr1 dhcp vlan 0 security-mode 3

            Updated bandwidth
                system bandwidth wan0 max 16000

    5.) Update firewall security zone, update bandwidth

    6.) Save and reboot the appliance. Here, if the image with the issue is used, appliance will get stuck in reboot loop with the below message. These should not be seen with the image which has the fix.

    Feb  3 11:03:15 2021 bbabu-ecvd mdinit: Running system image: ECOS <redacted-ip>_88608 #1-dev 2020-12-16 22:22:05 x86_64 sptest@yocto-app-build7:unknown
    Feb  3 11:17:27 2021 bbabu-ecvd tunneld[7911]: CPU 0 TID 140509518402880: [tunneld.ERR]: cl3rt_basic_routing_if: Failed to delete IPv4 route from main table for wan0.22.
    Feb  3 11:17:27 2021 bbabu-ecvd tunneld[7911]: CPU 0 TID 140509518402880: [tunneld.ERR]: cl3rt_rem_add_connected_routes_4_vlan_ifc_in_all_RT: failed to del routes for wan0.22
    Feb  3 11:17:27 2021 bbabu-ecvd tunneld[7911]: CPU 0 TID 140509518402880: [tunneld.ERR]: topo_handle_one_vrf_change(), ccfg_topo.c:983, build 1: Error code 1 returned
    Feb  3 11:17:27 2021 bbabu-ecvd tunneld[7911]: CPU 0 TID 140509518402880: [tunneld.ERR]: ccfg_topo_rtr_handle_dhcp_misc_change(), ccfg_topo.c:1281, build 1: Error code 1 returned
    Feb  3 11:17:27 2021 bbabu-ecvd tunneld[7911]: CPU 0 TID 140509518402880: [tunneld.ERR]: ccfg_topo_rtr_handle_change(), ccfg_topo.c:1563, build 1: Error code 1 returned
    Feb  3 11:17:27 2021 bbabu-ecvd tunneld[7911]: CPU 0 TID 140509518402880: [tunneld.ERR]: ccfg_topo_rtr_mode_cfg(), ccfg_topo.c:2728, build 1: Error code 1 returned

    7.) Manually configure  static IP address on WAN1 interface and WAN1 tagged interface. At this point WAN0 will have tagged interface with DHCP acquired IP address, WAN1 will have manually configured static IP address on main interface and tagged interface.

    8.) Save and reboot the appliance. No crash should be observed when the appliance is loaded with image which has the fix.

    """
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        [s.execute('logging local info') for s in self.spsessions]
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tga = self.tgs[0]  # Traffic Client A
        self.tgb = self.tgs[1]  # Traffic Server B
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.gmssession = session.Gms_Shell(self.gms_host)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()

        self.security_mode_text = ["Allow All", "Harden", "Stateful", "Stateful + SNAT"]
        self.security_modes = [0, 1, 2, 3]
        # security-mode 3: 0: Allow All, 1: Harden, 2: Stateful, 3: Stateful + SNAT
        self.security_mode = self.security_modes[0]
        self.security_text = self.security_mode_text[0]

        self.dhcp_log = "dhcp.log"
        self.dhclient_log = "dhcient.log"
        self.dhcp_server_subnets = self.drive_data['dhcp_server_subnets']
        self.sub_intf_ip = self.drive_data['sub_intf_ip']

        self.tga_eth1 = self.tb_para["TG1_DPIP"]
        self.tgb_eth1 = self.tb_para["TG2_DPIP"]
        self.wm1_eth2 = self.tb_para["WANEM_DPIP2"]
        self.wm1_eth1 = self.tb_para["WANEM_DPIP1"]

        self.vxa_wan0 = self.tb_para["SP1_APPIP"]
        self.vxa_wan1 = self.tb_para["SP3_APPIP"]
        self.vxb_wan0 = self.tb_para["SP2_APPIP"]
        logger.info(self.vxb_wan0)
        self.vxb_wan1 = self.tb_para["SP4_APPIP"]

        self.num1 = "1" + self.vxa_wan0.split(".")[1]
        self.vxa_wan0_vlan = "10.%s.%s" % (self.num1, self.vxa_wan0.split(".")[2] + "." + self.vxa_wan0.split(".")[3])
        self.vxa_wan0_vlan_nexthp = "%s1" % re.findall(r'.*\.', self.vxa_wan0_vlan)[0]

        logger.info(self.vxb_wan0)
        self.vxb_wan0_vlan = "10.%s.%s" % (self.num1, self.vxb_wan0.split(".")[2] + "." + self.vxb_wan0.split(".")[3])
        self.vxb_wan0_vlan_nexthp = "%s1" % re.findall(r'.*\.', self.vxb_wan0_vlan)[0]

        self.vxb_wan1_vlan = "10.%s.%s" % (self.num1, self.vxb_wan1.split(".")[2] + "." + self.vxb_wan1.split(".")[3])
        self.vxb_wan1_vlan_nexthp = "%s1" % re.findall(r'.*\.', self.vxb_wan1_vlan)[0]

        self.policy = ["append", "replace", "forward", "discard"]

        self.beyond8200 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0367')))
        self.beyond8300 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0369')))
        self.beyond9010 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0387')))

        assert_equal(os.environ['CHECK_ERROR_LOG'],"ENABLED", "Please enable env var CHECK_ERROR_LOG")
        assert_equal(os.environ['CHECK_SNAPSHOT_AND_LOG_ERRORS'],"ENABLED","Please enable env var CHECK_SNAPSHOT_AND_LOG_ERRORS")

    def test_01_cfd_vxoa_56752_EC_reboot_with_wan_vlan_dhcp_intf(self):
        self.step.genStep("create DHCP server on wanem1")
        self.configVlanOnWanem()
        self.setupDHCPServer(self.wanemsessions[0], self.dhcp_server_subnets[0], self.dhcp_server_subnets[1], self.dhcp_server_subnets[2])
        self.writeDHCPLogOnServer(self.wanemsessions[0])

        self.step.genStep("Enable DHCP client on WAN0 and WAN1 untagged/main interface.")
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan0')
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan1')
        time.sleep(60)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan0", isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan1", isStarted=True)

        self.step.genStep("Verify that WAN0 interface has the IP address allocated and WAN1 interface will keep trying "
                          "to acquire DHCP IP address.")
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        try:
            self.dhcp_vxb_wan1_ip = self.verifyIPAllocation(self.spsessions[1], 'wan1', self.vxb_wan1)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

        self.step.genStep("Save and reboot the appliance")
        self.__reboot_appliance()
        self.success = True

        self.step.genStep("AFTER REBOOT : Verify that WAN0 interface has the IP address allocated and WAN1 interface "
                          "will keep trying to acquire DHCP IP address.")
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        try:
            self.dhcp_vxb_wan1_ip = self.verifyIPAllocation(self.spsessions[1], 'wan1', self.vxb_wan1)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

        self.step.genStep("Add tagged WAN0, WAN1 interface using the reference commands "
                          "Update firewall security zone, update bandwidth")
        self.configVlanSubInterfaces(action="add_tagged_dhcp")

        self.step.genStep("BEFORE REBOOT : Verify that WAN0 interface has the IP address allocated and WAN1 interface "
                          "will keep trying to acquire DHCP IP address.")
        time.sleep(120)
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.dhcp_vxb_wan0_vlan_10_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.sub_intf_ip[0])
        try:
            self.dhcp_vxb_wan1_ip = self.verifyIPAllocation(self.spsessions[1], 'wan1', self.vxb_wan1)
            self.dhcp_vxb_wan1_vlan_20_ip = self.verifyIPAllocation(self.spsessions[1], 'wan1.20', self.sub_intf_ip[1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

        self.step.genStep("Save and reboot the appliance. Here, if the image with the issue is used, appliance will get"
                          " stuck in reboot loop with the below message. "
                          "These should not be seen with the image which has the fix.")
        self.__reboot_appliance()
        self.success = True
        self.check_snapshots_errors_after()
        self.step.genStep("AFTER REBOOT : Verify that WAN0 interface has the IP address allocated and WAN1 interface "
                          "will keep trying to acquire DHCP IP address.")
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.dhcp_vxb_wan0_vlan_10_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.sub_intf_ip[0])
        try:
            self.dhcp_vxb_wan1_ip = self.verifyIPAllocation(self.spsessions[1], 'wan1', self.vxb_wan1)
            self.dhcp_vxb_wan1_vlan_20_ip = self.verifyIPAllocation(self.spsessions[1], 'wan1.20', self.sub_intf_ip[1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

        self.step.genStep("Manually configure  static IP address on WAN1 interface and WAN1 tagged interface."
                          " At this point WAN0 will have tagged interface with DHCP acquired IP address,"
                          " WAN1 will have manually configured static IP address on main interface and tagged interface.")
        self.configVlanSubInterfaces(action="add_static")

        self.step.genStep("Save and reboot the appliance. No crash should be observed when the appliance"
                          " is loaded with image which has the fix.")
        self.__reboot_appliance()
        self.success = True
        self.check_snapshots_errors_after()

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

        # configure_content_2 = 'DHCPDARGS=[eth2, eth2.10]'
        # sess.execute("mv -f /etc/systemd/system/dhcpd.service /etc/systemd/system/dhcpd.service.bkp")
        # sess.execute("echo %s > /etc/systemd/system/dhcpd.service" % configure_content_2)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")

        result = sess.execute("service  dhcpd status")
        assert_true("Active: active (running)" in result)

    def __reboot_appliance(self):
        for i in range(1,2):
            self.spsessions[i].execute('wr m')
            self.spsessions[i].execute('reboot')
            session.waitForAppliancesToReboot([self.spsessions[i]])
        time.sleep(50)
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def configVlanSubInterfaces(self,action="add_dhcp"):
        self.step.genStep("Create WAN sub-interfaces with VLANs on Appliances as per CFD")
        if action == "add_tagged_dhcp":
            cmd = """
system router rtr3 dhcp vlan 10 inbound-max-bw 10000		
system router rtr3 dhcp vlan 10 label 93		
system router rtr3 dhcp vlan 10 outbound-max-bw 4000		
system router rtr3 dhcp vlan 10 security-mode 3		
system router rtr3 dhcp vlan 10 segment 0		
system router rtr3 dhcp vlan 10 target-in-thres 95.000000000		
system router rtr3 dhcp vlan 10 target-out-thres 95.000000000		
system router rtr3 dhcp vlan 10 zone 0
system router rtr3 dhcp vlan 0 security-mode 3
system router rtr4 dhcp vlan 20 inbound-max-bw 10000		
system router rtr4 dhcp vlan 20 label 93		
system router rtr4 dhcp vlan 20 outbound-max-bw 4000		
system router rtr4 dhcp vlan 20 security-mode 3		
system router rtr4 dhcp vlan 20 segment 0		
system router rtr4 dhcp vlan 20 target-in-thres 95.000000000		
system router rtr4 dhcp vlan 20 target-out-thres 95.000000000		
system router rtr4 dhcp vlan 20 zone 0
system router rtr4 dhcp vlan 0 security-mode 3
system bandwidth wan0 max 32000
"""
            for line in cmd.splitlines():
                output = self.spsessions[1].execute(line)
        elif action == "add_static":
            cmd2 = """
no system router rtr4 dhcp  vlan 0
no system router rtr4 dhcp  vlan 20
system router rtr4 create interface wan1 wan
system router rtr4 ip <redacted-ip> /24 nexthop <redacted-ip> vlan 20
system router rtr4 ip <redacted-ip> /24 nexthop <redacted-ip> vlan 20
system router rtr4 ip <redacted-ip> inbound-max-bw 0
system router rtr4 ip <redacted-ip> outbound-max-bw 2000
system router rtr4 ip <redacted-ip> security-mode 0
system router rtr4 ip <redacted-ip> segment 0
system router rtr4 ip <redacted-ip> target-in-thres 95.000000000
system router rtr4 ip <redacted-ip> target-out-thres 95.000000000
system router rtr4 ip <redacted-ip> zone 0
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" /24 nexthop """+self.tb_para['WANEM2_DPIP2']+""" vlan 0
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" /24 nexthop """+self.tb_para['WANEM2_DPIP2']+""" vlan 0
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" inbound-max-bw 0
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" label 2
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" outbound-max-bw 2000
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" security-mode 0
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" segment 0
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" target-in-thres 95.000000000
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" target-out-thres 95.000000000
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" zone 0
"""
            for line in cmd2.splitlines():
                output = self.spsessions[1].execute(line)

        elif action == "unconfig_and_restore":
            cmd2 = """
no system router rtr3 dhcp  vlan 0
no system router rtr3 dhcp  vlan 10
no system router rtr4 dhcp  vlan 0
no system router rtr4 dhcp  vlan 20
system router rtr3 create interface wan0 wan
system router rtr3 ip """+self.tb_para['SP2_APPIP']+""" /24 nexthop """+self.tb_para['WANEM_DPIP2']+""" vlan 0
system router rtr3 ip """+self.tb_para['SP2_APPIP']+""" inbound-max-bw 0
system router rtr3 ip """+self.tb_para['SP2_APPIP']+""" outbound-max-bw 50000
system router rtr3 ip """+self.tb_para['SP2_APPIP']+""" label 1
system router rtr4 create interface wan1 wan
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" /24 nexthop """+self.tb_para['WANEM2_DPIP2']+""" vlan 0
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" inbound-max-bw 0
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" outbound-max-bw 50000
system router rtr4 ip """+self.tb_para['SP4_APPIP']+""" label 2
"""
            for line in cmd2.splitlines():
                output = self.spsessions[1].execute(line)

    def restoreVlanOnWanem(self):
        self.step.genStep("Delete WAN sub-interfaces with VLANs on WANEM1.")
        self.wanemsessions[0].execute("ip link delete eth2.10")

    def configVlanOnWanem(self):
        self.step.genStep("Create WAN sub-interfaces with VLANs on WANEM1.")
        self.wanemsessions[0].execute("vconfig add eth2 10")
        self.wanemsessions[0].execute(("ifconfig eth2.10 " + lab_credentials.get('ip_2277') + " netmask 255.255.255.0 broadcast " + lab_credentials.get('ip_2279') + " up"))
        # self.wanemsessions[0].execute("ip link add link eth2 name eth2.10 type vlan id 10")
        # self.wanemsessions[0].execute("ifconfig eth2.10 <redacted-ip>/24")

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.stopDHCPServer(self.wanemsessions[0])
            self.restoreVlanOnWanem()
            self.configVlanSubInterfaces(action="unconfig_and_restore")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

