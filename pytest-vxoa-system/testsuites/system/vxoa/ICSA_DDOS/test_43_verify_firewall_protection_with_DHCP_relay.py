import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_vrf_temp import SystemVxoaDhcpRelayVrfTemp


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.test_43_verify_firewall_protection_with_DHCP_Relay,
    pytest.mark.vxoa_ddos_icsa
]

class Test_43_Verify_Firewall_Protection_With_DHCP_Relay(Systemvxoaicsaddos, DhcpHelpers, TestCase):
    """
    VXOA-00XX: Test_32_Verify_Firewall_Logging
    author: <redacted>
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify FPP funtionality with DHCP relay.
    Steps:
    1. Configure FPP.
    2. Configure appliance a DHCP Relay
    3. Verify DHCp packets are allowed and client get's the ip
    4. Send traffic and verify that the traffic is monitored
    Testcase Covered:
    1. Verify firewall protection profile with DHCP relay.
    2. Verify firewall protection profile with DHCP relay after reboot.
    """

    def before(self):
        self.orig_deploymentjson = None
        self.orig_interfacecontent = None
        self.lanVlanId = 0
        self.reboot_required = False
        self.host = []
        self.staticIp = []
        self.staticMac = []
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))

        assert_true(self.beyond9200, "Feature not supported in this version, exiting")

        # Default Parameters Definition
        self.interfaceNO = [0, 1, 2]
        self.interfaceName = ["eth1", "eth2"]
        self.lanInterfaceNO = ['0', '1']
        self.lanInterfaceName = ["lan0", "lan1"]
        self.tgInterface = 1
        self.lease = 3600
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.lanVlanId = 0
        self.reboot_required = False
        self.dhcpclient = self.tgs_info[1]
        self.dhcprelay = self.sps[1]
        self.dhcpserver = self.tgs_info[0]
        self.client_mac = self.getTgMacAddress(tg=self.dhcpclient, intf=self.interfaceName[0])
        self.dhcpserverip = self.getIntfIP(sess=self.tg_ses[0], intf="eth1", cli_type='tgcli')
        self.policy = ['append']
        self.max_bw = applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW']
        self.dhcp_options = []
        self.options_check = False
        self.acquired_ip_list = []
        self.nepk = None
        self.zone_name = "Default"
        self.seg_name = "Default"
        self.profile_name = "custom_threshold"
        self.security_settings = "3_way"
        self.preset_threshold_type = "custom"
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.tga_eth1_ip = self.getIntfIP(sess=self.tg_ses[0], intf="eth1", cli_type='tgcli')
        self.ol_name = "custom_threshold"
        self.min_max_action = copy.deepcopy(self.drive_data['min_max_action'])
        self.classification = copy.deepcopy(self.drive_data['classification'])
        self.metric = copy.deepcopy(self.drive_data['metric'])
        self.protocol = copy.deepcopy(self.drive_data['protocol'])
        self.tid = {
                "0": {
                    "self": 0,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 3,
                    "metric": "concurrent-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 2,
                    "protocol": "all"
                },
                "1": {
                    "self": 1,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "aggressive-ageing",
                    "max_value": 0,
                    "max_value_percent": 0.6000000238418579,
                    "metric": "new-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.4000000059604645,
                    "protocol": "all"
                },
                "2": {
                    "self": 2,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "aggressive-ageing",
                    "max_value": 0,
                    "max_value_percent": 0.8999999761581421,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.6000000238418579,
                    "protocol": "all"
                },
                "3": {
                    "self": 3,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 40,
                    "metric": "concurrent-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 20,
                    "protocol": "all"
                }
            }

        #self.init()
        # self.mac = self.getMacAddress(self.interfaceName)
        # self.defaultRoute = self.getDefaultRoute()
        # self.lan_interface = self.drive_data['lan_interface']
        self.dhclient_lease_file = ["/var/lib/dhclient/dhclient--eth1.lease", "/var/lib/dhclient/dhclient-eth1.leases"]
        self.step.genStep("Configure overlay")
        self.configInterfaceLabel()
        self.configOverlayManagerProperties()
        self.configACL()
        self.createOverlay()
        self.step.genStep("Overlay is configured and Tunnels are Up")


    def test_43_Verify_Firewall_Protection_With_DHCP_Relay(self):
        self.before()
        self.nepk_list = self.getAllApplianceID()
        self.step.genInfo("Get Zone Id's for ")
        zone_id = self.get_seg_zone_id(zone_name=self.zone_name, seg_name=self.seg_name)
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        protection_profile = {
            "profileMaps": [],
            "profiles": []
        }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], protection_profile)
        self.step.genInfo("Configure a protection profile")
        profile_maps = [[zone_id, self.profile_name]]
        self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                             profile_name=self.profile_name, profile_maps=profile_maps, ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type,tid=self.tid)
        self.spsessions[0].execute("clear ddos stats")
        self.clear_config(tg=self.tg_ses[0], sess=self.spsessions[0])
        self.__enableLocalSubnets()
        self.DhcpClientSetup()
        self.dhcpserver['tgsess'].execute("service dhcpd restart")
        json_data = applianceGet(RestURL.DEPLOYMENT, self.dhcprelay)
        self.setupDHCPRelay(json_data, interfaceNO=self.interfaceNO[0], dhcpserver=self.dhcpserverip,
                            policy=self.policy[0], dhcprelay=self.dhcprelay)
        self.verifyDHCPRelayConfigurationByCLI(dhcprelay=self.dhcprelay)
        mgmt_json_data = applianceGet(RestURL.MANAGEMENT_SERVICES, self.dhcprelay)
        mgmt_json_data['dhcrelay']['srcinf'] = self.lanInterfaceName[0]
        time.sleep(10)
        ret = appliancePost(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.dhcprelay)

        # enable tgb dhcp interface
        self.enableDHCPInterfaceOnTG(tg=self.dhcpclient, interfaceNO=self.interfaceNO[1])
        # initiate discover message
        self.dhcpclient['tgsess'].execute("ifdown %s" % self.interfaceName[0])
        time.sleep(5)
        self.dhcpclient['tgsess'].execute("ifup %s" % self.interfaceName[0])

        self.dhcpclient_dhcp_ip = self.getIntfIP(sess=self.dhcpclient['tgsess'], intf=self.interfaceName[0], cli_type='tgcli')

        clients = self.verifyRelayFunctionalityOnClient(interfaceName=self.interfaceName[0], client_mac=self.client_mac)
        self.step.genStep("Following ip are assigned from the server pool")
        self.step.genInfo(clients)
        self.verifyDHCPStatusOnServer(self.dhcpserver['tgsess'], clients)
        self.spsessions[0].execute("clear ddos stats")
        self.dhcpclient['tgsess'].execute('cd /root/dhtest-master')
        self.dhcpclient['tgsess'].execute('./dhcp_clients.py -s 10 -i eth1')
        time.sleep(10)
        self.verify_ddos_flow(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name, proto="ICMP",
                              max_action='None')
        self.flowdetails = self.getFlowDetailRest(src_ip=self.sp1_lan0_ip,dst_ip=self.testbed_params["TG1_DPIP"],
                                                  port='67', sp=self.sps[0])
        assert_equal(self.flowdetails['General']['Firewall Protection']['DoS Monitored'], 'Yes')

        self.dhcpclient['tgsess'].execute('yes | cp /etc/sysconfig/network-scripts/ifcfg-eth1.bak /etc/sysconfig/network-scripts/ifcfg-eth1')
        self.dhcpclient['tgsess'].execute('service network restart')
        ret = appliancePost(RestURL.DEPLOYMENT, json_data,self.dhcprelay)
        self.gmsrest.removeApplyOverlay()
        self.step.genInfo('Start DHCP relay service on wanem 1')
        self.wanem1_sess.execute('dhcrelay -i eth2 -i eth1 %s'%self.dhcpserverip)
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan0')
        self.step.genInfo("verify Ip assignment")
        time.sleep(10)
        client_ip = self.getIntfIP(sess=self.spsessions[1], intf="wan0", cli_type='spcli')
        assert_true(client_ip)
        self.step.genInfo('Reboot appliance and verify IP assignment')
        self.rebootAppliances()
        client_ip = self.getIntfIP(sess=self.spsessions[1], intf="wan0", cli_type='spcli')
        assert_true(client_ip)

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)

    def DhcpClientSetup(self):
        self.orig_interfacecontent = self.tgs_info[1]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("%s" % ret)
            self.step.genStep("TearDown started")
            self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
            pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
            pp_json['profiles'] = []
            pp_json['profileMaps'] = []
            postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
            self.step.genStep("Restore TG network.")
            self.dhcpclient['tgsess'].execute(
                'yes | cp /etc/sysconfig/network-scripts/ifcfg-eth1.bak /etc/sysconfig/network-scripts/ifcfg-eth1')
            self.dhcpclient['tgsess'].execute('service network restart')
            self.tgs[0].execute('ip link delete eth1.%s' % self.vlan_id)
            # Re-apply the original overlay settings
            self.restoreInterfaces(self.spsessions, self.sps)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)