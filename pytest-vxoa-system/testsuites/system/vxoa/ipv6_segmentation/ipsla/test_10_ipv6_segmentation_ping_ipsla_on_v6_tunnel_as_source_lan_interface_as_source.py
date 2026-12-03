import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from retry import retry


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_ipsla,
    pytest.mark.test_10_ipv6_segmentation_ping_ipsla_on_v6_tunnel_as_source_lan_interface_as_source
]
class Test_10_ipv6_segmentation_ping_ipsla_on_v6_tunnel_as_source_lan_interface_as_source(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-: IPSLA on appliance with ping monitor are added for IPv6 interfaces
    Description:  IPv6 wan label and verify that the IPSLA rule is successfully created for that interface,
    and the monitor is up.
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Configure labels on v6 interface .
        2.Configure IPSLA on appliance with ping monitor.
        2.verify that  IPSLA is up.


    """

    def setUp(self):
        self.init()
        self.step.genInfo("take a backup of the deployment profile")
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.deep_app2_deployment = copy.deepcopy(self.app2_deployment)
        self.ecvb_wan0_ipv6 = self.tb_params["ECVB-WAN0-V6"]
        # self.mask = 24
        self.wan_ifname = 'wan0'

        wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        self.src_wanem_name = wanems[0]['name']
        self.flow_ips = [self.tb_params["WANEM0-ETH2-V6"]]
        self.vrf=['ADMIN','CLIENT','Default']
        self.lan_ifname='lan0'
        self.srcSubnet = ("::/0")
        self.destSubnet = ("::/0")
        self.protocol = "icmp"
        self.destport = "0"
        self.targetPort = "0"
        self.targetIp = self.tb_params["TGB1-ETH1-V6"]
        self.b_ne = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.label = "MPLS1"
        self.label1 = "INET1"
        self.lan_label= "Data"
        self.interfaces = [self.lan_ifname]
        self.sub_interfaces = [
            {"phy_interface": self.lan_ifname,
             "vrf": "Default",
             "label": self.lan_label ,
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]
        self.sub_interfaces_1 = [
            {"phy_interface": self.wan_ifname,
             "vrf": "Default",
             "label": self.label,
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]

        self.mgr_port_monitor = "MGR_ip-monitor_2"
        self.opr_port_monitor = "OPR_ip-monitor_3"
        self.mgr_ip_monitor = None
        self.opr_ip_monitor = None
        self.mgr_vrrp_monitor = None
        self.opr_vrrp_monitor = None
        self.up_action = "def-alarm"
        self.dn_action = "alarm"
        self.attributes_type = None



    def test_10_ipv6_segmentation_ping_ipsla_on_v6_tunnel_as_source_lan_interface_as_source(self):

        # self.config_dhcp_ip_on_wan_intf(self.sps[0], wan_intf='wan1', label=self.label1)
        self.config_dhcp_ip_on_wan_intf(self.sps[2], wan_intf='wan1', label=self.label1)
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,sub_int_update=True,
                                        sub_interfaces=self.sub_interfaces_1,
                                           interfaces=['wan0'], label_update=True, labels=[self.label])
        self.update_deployment_profile_vrf(sp=self.sps[2], all_update=False,sub_int_update=True,
                                        sub_interfaces=self.sub_interfaces_1,
                                           interfaces=['wan0'], label_update=True, labels=[self.label])
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,
                                           interfaces=[self.interfaces[0]], label_update=True, labels=['Voice'])
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,sub_int_update=True,
                                        sub_interfaces=self.sub_interfaces,
                                           interfaces=[self.interfaces[0]], label_update=True, labels=[self.lan_label])
        # self.update_deployment_profile_vrf(sp=self.sps[2], all_update=False, sub_int_update=True,
        #                                    sub_interfaces=self.sub_interfaces,
        #                                    interfaces=[self.interfaces[0]], label_update=True, labels=[self.lan_label])
        time.sleep(60)
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["1"], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": [ "local_breakout","backhaul_via_overlay"],
                                             "localBreakout": {"primary": ["2"], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(60)

        #create ping
        self.step.genStep("Configure IP SLA on appliance.")

        self.spsessions[0].execute("ip-tracking manager MGR_ip-monitor_2 attributes operation=OPR_ip-monitor_3;up-action=def-alarm;dn-action=alarm;interval=30")
        self.spsessions[0].execute("ip-tracking manager MGR_ip-monitor_2 label-id 0")
        self.spsessions[0].execute("ip-tracking operation OPR_ip-monitor_3 attributes type=ip-monitor;"
                                   "ip-monitor-ip=<redacted-ip>;ka=5;up-thresh=3;dn-thresh=30;sample-int=300;"
                                   "loss-up-thresh=0;loss-dn-thresh=0;rtt-up-thresh=0;rtt-dn-thresh=0;"
                                   "tunnel-name=to_SQA-AUTO23-ECVC_Catchall;metric-combination=metric-or;"
                                   "src-port-label=5;force-dns=false")
        time.sleep(120)

        self.step.genStep("verify ipsla rules generated")
        self.checkIPSLAStateUp()

        self.step.genStep("Verify the IPSLA Down action by shutdown the lan0 interface")
        self.spsessions[0].execute("interface lan0 shutdown")
        time.sleep(90)
        self.checkIPSLAStateDown()

        self.step.genStep("Verify the IPSLA Down action:Alram raised")
        assert_true(self.verifyAlarms(sp=self.sps[0]))

        self.step.genStep("Verify the IPSLA up action by shutdown the lan0 interface")
        self.spsessions[0].execute("no interface lan0 shutdown")


    @retry(Exception, delay=60, tries=10)
    def down_alarm_cleared(self):
        try:
            self.step.genStep("Verify the IPSLA Down action:Alram cleared")
            assert_false(self.verifyAlarms(sp=self.sps[0]))
            self.checkIPSLAStateUp()
        except Exception as error:
            logger.info(error)
            raise


    def tearDown(self):
        try:
            self.spsessions[0].execute("no interface lan0 shutdown")
            self.restore_deployment(sp=self.sps[0])
            self.restore_deployment(sp=self.sps[2],deployment=self.deep_app2_deployment)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeBIO()
            self.deleteIPSLARule()
            # self.abortTraffic(only_source=True)




