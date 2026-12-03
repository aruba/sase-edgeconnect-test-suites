import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http_offshore7,
    pytest.mark.test_ipsla_http_wan1_primarys_both_down_distunnel_up_entunnel
]
class TestIpslaHTTPWan1PrimarysBothDownDisTunnelUpENTunnel(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-42021: Configure Interent PT tunnel overlay using two PT tunnels as Primary; set two HTTP Ping monitors to monitor both PT tunnels. During the event of both HTTP Ping monitor down; traffic should take Back haul Internet traffic and goes into overlay
    author: ytan
    """

    def init(self):
        """
        ip-tracking action DN_ACTION_subnet-adv_4 attributes type=tun-up;tun-alias=pt_test
        ip-tracking action UP_ACTION_tun-dn_10 attributes type=tun-dn;tun-alias=pt_test
        ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=UP_ACTION_tun-dn_10;dn-action=DN_ACTION_subnet-adv_4;interval=60
        ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=60;ka=90;up-thresh=2;dn-thresh=3;port-name=lan0
        """
        self.attributes_type = self.drive_data['attributes_type'][4]
        self.action_port = "wan1"
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][1]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][1]
        self.up_action = self.drive_data['up_action_http'][0]
        self.monitor_port = "wan1"
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "test_pt"
        self.acl_name = "test_acl"
        self.sess = self.spsessions[0]
        self.route_sess = self.wanemsessions[1]
        # for sess in self.spsessions:
        #     configSubnetsSharing(sess, 'disable')
        #     configLocalSubnetsSharing(sess, 'disable')

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['offshore7-tga', 'offshore7-tgb'], params_match_rule='full')
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b')
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tunnel_names = []

        self.url = lab_credentials.get('ipsla_host')
        self.testbed_eth0_gateway = (lab_credentials.get('ip_0509'))

        self.proxy_address = ""
        self.user_agent = ""
        self.proxy_port = 0
        self.http_request_timeout = 5
        self.interface = None
        self.keep_alive_interval = 30
        self.mark_up_after_x_succeed = 2
        self.mark_down_after_x_Failed = 1
        self.monitor_sampling_interval = 30

        self.down_action = None
        self.up_action = None
        self.comment = ""
        self.metric_default = 50

        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()

        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.beyond8192 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0357')))
        self.beyond901 = compareApplianceVersion(self.spsessions[0], "9.0.1")
        self.beyond833 = compareApplianceVersion(self.spsessions[0], "8.3.3")

        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')

        if self.beyond818:
            self.step.genStep('Starting to test the function of IP SLA.')
        else:
            self.step.genStep('Stoping testing the function of IP SLA because no IP SLA on this version.')
            sys.exit(0)

        self.sess = self.spsessions[0]
        self.route_sess = self.tga['tgsess']  # This configured for tga/wanem1 session which needs to configure post routing and forward
        self.init()

    def before(self):
        # Configure Internal subnet
        # Create Overlay(Disable ipsla)
        # Apply Overlay
        self.configureInternalSubnet()
        self.enableIpslaRule(False)
        self.add_Apply_Overlay()

    def add_Apply_Overlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep(
            "Add a new overlay '%s' and apply it to appliances." % self.ol)
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": self.ol, "match": {"acl": self.acl_name},
                'boostTraffic': False,
                "overlayFallbackOption": 2,
                "bondingPolicy": 2,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]},
                "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                   "localBreakout": {"primary": [wan_labels[self.drive_data['wan_labels'][1]]],
                                                     "backup": [wan_labels[self.drive_data['wan_labels'][0]]]}}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=3, loops=40, interval=20, passthroughinclude=False)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)
        self.pt_name = "Passthrough_Internet_%s" % self.ol
        self.ol_name = "to_OFFSHORE7-VXB_%s" % self.ol
        self.pt_name_primary = "Passthrough_MPLS_%s" % self.ol

    def configureInternalSubnet(self):
        self.step.genStep("Configure internal subnets")
        subnet_data = {
            "subnets": [
                (lab_credentials.get('ip_3021') + "/16"),
                (lab_credentials.get('ip_0449') + "/8")
            ]
        }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, subnet_data)
        self.step.genInfo(res)
        time.sleep(5)

    def enableIpslaRule(self, enable):
        self.step.genStep("Enable Ipsla Rule: %s." % enable)
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        data["enableIpslaRuleOrchestration"] = enable
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)

    def configHTTPIPSLA(self):
        if self.beyond8192:
            down_type = "tun-dn"
        else:
            down_type = "tun-down"

        self.step.genStep('Add IP SLA rule for HTTP Ping monitor on appliance.')
        json_data = {
            self.mgr_http_monitor: {
                "mgrName": self.mgr_http_monitor,
                "operation": {
                    self.opr_http_monitor: {
                        "type": "http-monitor",
                        "http-monitor-url": self.url,
                        "http-timeout": str(self.http_request_timeout),
                        "ka": str(self.keep_alive_interval),
                        "up-thresh": self.mark_up_after_x_succeed,
                        "dn-thresh": self.mark_down_after_x_Failed,
                        "port-name": self.monitor_port
                    }
                },
                "upAction": {
                    self.up_action: {
                        "type": self.drive_data['attributes_type'][5],
                        "tun-alias": self.pt_name
                    }
                },
                "downAction": {
                    self.dn_action: {
                        "type": down_type,
                        "tun-alias": self.pt_name,
                    }
                },
                "enable": True,
                "enabeStr": "Yes",
                "comment": "",
                "interval": str(self.monitor_sampling_interval),
                "gms_marked": False
            },
            "MGR_http-monitor_2": {
                "mgrName": "MGR_http-monitor_2",
                "operation": {
                    "OPR_http-monitor_3": {
                        "type": "http-monitor",
                        "http-monitor-url": "www.google.com",
                        "http-timeout": 10,
                        "ka": 10,
                        "up-thresh": 2,
                        "dn-thresh": 2,
                        "port-name": "wan0"
                    }
                },
                "upAction": {
                    "UP_ACTION_tun-up_5": {
                        "type": "tun-up",
                        "tun-alias": self.pt_name_primary,
                    }
                },
                "downAction": {
                    "DN_ACTION_tun-down_4": {
                        "type": down_type,
                        "tun-alias": self.pt_name_primary,
                    }
                },
                "enable": True,
                "enabeStr": "Yes",
                "comment": "",
                "interval": str(self.monitor_sampling_interval),
                "gms_marked": False
            }
        }
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[0])
        self.step.genStep("Create IPSLA Response: %s" % ret)

    def configureRoute(self, status=True):
        if status:
            res = self.route_sess.execute("iptables -L -t nat -nv")
            if "MASQUERADE" in res:
                pass
            else:
                self.route_sess.execute("iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE")
        else:
            res = self.route_sess.execute("iptables -L -t nat -nv")
            while "MASQUERADE" in res:
                self.route_sess.execute("iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE")
                res = self.route_sess.execute("iptables -L -t nat -nv")

    def checkDownResults(self):
        for i in range(30):
            response = self.sess.execute("show tunnel %s summary" % self.pt_name)
            count = response.count("Down - IP SLA Disabled")
            count1 = response.count("Up - IP SLA Disabled")
            if count == 1 or count1 == 1:
                self.step.genInfo("IP SLA disable the tunnel.")
                return
            else:
                time.sleep(2)
        assert_true(False, 'Disable tunnel failed.')

    def checkUpResults(self):
        for i in range(30):
            response = self.sess.execute("show tunnel %s summary" % self.pt_name)
            count = response.count("Up - Active")
            if count == 1:
                self.step.genInfo("Tunnels resotre to up/active.")
                return
            else:
                time.sleep(2)
        assert_true(False, 'Enable tunnel failed.')

    def test_ipsla_http_wan1_primarys_both_down_distunnel_up_entunnel(self):
        self.removeAllIPSLA()

        self.before()
        self.configHTTPIPSLA()
        self.do_additionalwork()
        self.route_sess = self.wanemsessions[0]
        self.configureRoute(status=True)
        self.route_sess = self.wanemsessions[1]
        self.configureRoute(status=True)
        self.step.genStep('First time, Verify IPSLA is Up')
        self.sendTraffic()
        self.checkIPSLAStateUp()
        time.sleep(4)
        self.checkUpResults()

        self.step.genStep('Second time, Change configuration to cause IPSLA Down')
        self.route_sess = self.wanemsessions[0]
        self.configureRoute(status=False)
        self.route_sess = self.wanemsessions[1]
        self.configureRoute(status=False)
        self.checkIPSLAStateDown()
        time.sleep(4)
        self.checkDownResults()
        self.verifyTraffic(self.sess, self.ol_name, self.tb_para["TG3_DPIP"], self.tb_para["TG4_DPIP"])

        self.step.genStep('Third time, Restore configuration to cause IPSLA Up again')
        self.route_sess = self.wanemsessions[0]
        self.configureRoute(status=True)
        self.route_sess = self.wanemsessions[1]
        self.configureRoute(status=True)
        self.checkIPSLAStateUp()
        time.sleep(4)
        self.checkUpResults()
        self.after()

    def sendTraffic(self):
        self.tga['tgsess'].execute("nohup ping %s &" % self.tb_para["TG4_DPIP"])

    def verifyTraffic(self, spsession, tunnelName, srcIP, dstIP):
        for i in range(20):
            self.flows = self.fCli.get_Flows(spsession, ['0'])
            self.flows['Flows'] = [x for x in self.flows['Flows'] if (x['ip1'] == srcIP and x['ip2'] == dstIP) or (x['ip1'] == dstIP and x['ip2'] == srcIP)]
            logging.info("---------Loop %s: %s." % (i + 1, self.flows["Flows"]))
            for flow in self.flows['Flows']:
                if flow['tunnel'] == tunnelName:
                    return True
            time.sleep(2)
        assert_true(False, "Didn't see expected traffic after 20 loops")

    def after(self):
        self.step.genStep("Configure internal subnets")
        subnet_data = {
            "subnets": [
                (lab_credentials.get('ip_3021') + "/16"),
                (lab_credentials.get('ip_0449') + "/8")
            ]
        }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, subnet_data)
        self.step.genInfo(res)
        time.sleep(5)

    def tearDown_Case(self):
        self.tga['tgsess'].execute("killall ping")