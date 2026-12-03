import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http_offshore7,
    pytest.mark.test_ipsla_http_wan0_label_wan0_wan1_down_removelocalsubnet_up_entunnel
]
class TestIpslaHTTPWan0LabelWan0Wan1DownRemoveLocalSubnetUpENTunnel(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41922: Configure two HTTP Ping montior using Lables on wan0/wan1 interfaces, { Ka,up threshold,dn threshold ,interval} = defaults, down action= removal local subnets ,up-action=enable tunnel
    author: ytan
    """

    def init(self):
        """
       ip-tracking action DN_ACTION_subnet-rmv_4 attributes type=subnet-rmv;port-name=wan0
       ip-tracking action UP_ACTION_tun-up_5 attributes type=tun-up;tun-alias=test_pt
       ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=UP_ACTION_tun-up_5;dn-action=DN_ACTION_subnet-rmv_4;interval=30
       ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=30;ka=30;up-thresh=2;dn-thresh=3;port-name=wan0
        """
        self.attributes_type = self.drive_data['attributes_type'][0]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][12]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][1]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][1]
        self.up_action = self.drive_data['up_action'][5]
        self.monitor_port = self.drive_data['monitor_port'][1]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "test_pt"
        self.sess = self.spsessions[0]
        self.route_sess = self.wanemsessions[0]

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['offshore7-tga', 'offshore7-tgb'], params_match_rule = 'full')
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

        # self.url = lab_credentials.get('ipsla_dev_host')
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
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()

        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.beyond901 = compareApplianceVersion(self.spsessions[0], "9.0.1")
        self.beyond833 = compareApplianceVersion(self.spsessions[0], "8.3.3")

        if self.beyond818:
            self.step.genStep('Starting to test the function of IP SLA.')
        else:
            self.step.genStep('Stoping testing the function of IP SLA because no IP SLA on this version.')
            sys.exit(0)

        self.sess = self.spsessions[0]
        self.route_sess = self.tga['tgsess'] # This configured for tga/wanem1 session which needs to configure post routing and forward
        self.restoreLabels()
        self.init()

    def before(self):
        self.createPassthroughTunnel(self.spsessions[0], from_ip=self.tb_para['SP1_APPIP'], to_ip=("0.0.0.0"))
        self.pt_name = "test_pt1"
        self.createPassthroughTunnel(self.spsessions[0], from_ip=self.tb_para['SP3_APPIP'], to_ip=("0.0.0.0"))
        self.pt_name = "test_pt"

    def systemVxoaIPSLATemp(self):
        self.removeAllIPSLA()

        self.before()
        self.configHTTPIPSLA()
        self.do_additionalwork()
        self.route_sess = self.wanemsessions[0]
        self.configureRoute(status=True)
        self.route_sess = self.wanemsessions[1]
        self.configureRoute(status=True)
        self.step.genStep('First time, Verify IPSLA is Up')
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

        self.step.genStep('Third time, Restore configuration to cause IPSLA Up again')
        self.route_sess = self.wanemsessions[0]
        self.configureRoute(status=True)
        self.route_sess = self.wanemsessions[1]
        self.configureRoute(status=True)
        self.checkIPSLAStateUp()
        time.sleep(4)
        self.checkUpResults()
        self.after()

    def getIPTrackingStatus(self):
        response = self.sess.execute("show ip-tracking ipsla-http-debug")
        lines = response.splitlines()
        status_list = []
        status = {}
        for line in lines:
            if ":" in line and "State" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()
                status_list.append(status)
                status = {}
        return status_list



    def checkIPSLAStateUp(self, loop=40):
        num = 0
        for i in range(loop):
            num = 0
            self.step.genInfo('Loop [%s]----Verify Oper Status to be Up' % i)
            status_list = self.getIPTrackingStatus()
            self.step.genInfo("Oper Status: %s" % str(status_list))
            for status in status_list:
                if self.beyond901 or self.beyond833:
                    if "Final State" in status and status['Final State'] == 'UP':
                        self.step.genInfo("Oper Status is Up now")
                        num = num + 1
                    else:
                        time.sleep(5)
                else:
                    if "State" in status and status['State'] == 'UP':
                        self.step.genInfo("Oper Status is Up now")
                        num = num + 1
                    else:
                        time.sleep(5)
            if num == 2:
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Up over %d times." % loop)

    def checkDownResults(self):
        pass

    def checkIPSLAStateDown(self, loop=40):
        num = 0
        for i in range(loop):
            num = 0
            self.step.genInfo('Loop [%s]----Verify Oper Status to be Down' % i)
            status_list = self.getIPTrackingStatus()
            self.step.genInfo("Oper Status: %s" % str(status_list))
            if self.beyond901 or self.beyond833 :
                for status in status_list:
                    if "Final State" in status and status['Final State'] == 'DOWN':
                        self.step.genInfo("Oper Status is Down now")
                        num = num + 1
                    else:
                        time.sleep(10)
            else:
                for status in status_list:
                    if "State" in status and status['State'] == 'DOWN':
                        self.step.genInfo("Oper Status is Down now")
                        num = num + 1
                    else:
                        time.sleep(10)
            if num == 2:
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Down over %d times." % loop)

    def configHTTPIPSLA(self):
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
                        "port-label": "Internet"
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
                        "type": self.drive_data['attributes_type'][0],
                        "tun-alias": self.pt_name,
                        "port-label": "Internet"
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
                        "http-monitor-url": "www.baidu.com",
                        "http-timeout": 10,
                        "ka": 10,
                        "up-thresh": 2,
                        "dn-thresh": 2,
                        "port-label": "MPLS"
                    }
                },
                "upAction": {
                    "UP_ACTION_tun-up_5": {
                        "type": "tun-up",
                        "tun-alias": "test_pt1"
                    }
                },
                "downAction": {
                    "DN_ACTION_subnet-rmv_4": {
                        "type": "subnet-rmv",
                        "port-label": "MPLS"
                    }
                },
                "enable": True,
                "enabeStr": "Yes",
                "comment": "",
                "interval": str(self.monitor_sampling_interval),
                "gms_marked": False
            }
        }
        self.step.genStep("Create data: %s" % str(json_data))
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[0])
        self.step.genStep("Create IPSLA Response: %s" % ret)

    def checkDownResults(self):
        for i in range(30):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len1 = self.tb_para['SP1_APPIP'][:-2] + '0/24'
            spa_prefix_len2 = self.tb_para['SP3_APPIP'][:-2] + '0/24'
            is_find = False
            for i in range(lines_count):
                if spa_prefix_len1 in lines[i].strip() or spa_prefix_len2 in lines[i].strip():
                    self.step.genStep("IP SLA rule doesn't work")
                    is_find = True
                    break
            if not is_find:
                return
            else:
                time.sleep(10)
        assert_false(True, "The specified IP %s or %s didn't remove from subnet list" % (spa_prefix_len1, spa_prefix_len2))

    def checkUpResults(self):
        for i in range(30):
            self.pt_name = "test_pt"
            response = self.sess.execute("show tunnel %s summary" % self.pt_name)
            count = response.count("Up - Active")
            if count == 1:
                self.step.genInfo("Tunnels resotre to up/active.")
                self.pt_name = "test_pt1"
                response = self.sess.execute("show tunnel %s summary" % self.pt_name)
                count = response.count("Up - Active")
                if count == 1:
                    self.step.genInfo("Tunnels resotre to up/active.")
                    return
            else:
                time.sleep(4)
        assert_true(False, 'Enable tunnel failed.')

    def test_ipsla_http_wan0_label_wan0_wan1_down_removelocalsubnet_up_entunnel(self):
        self.systemVxoaIPSLATemp()

    def tearDown_Case(self):
        self.step.genStep('Delete IP SLA on appliance')
        self.sess.execute('no interface tunnel test_pt1')
        self.sess.execute('no ip-tracking action DN_ACTION_subnet-rmv_4')
        self.sess.execute('no ip-tracking action UP_ACTION_tun-up_5')
        self.sess.execute('no ip-tracking manager MGR_http-monitor_2')
        self.sess.execute('no ip-tracking operation OPR_http-monitor_3')
        self.wanemsessions[0].execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
        self.wanemsessions[1].execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
        self.reboot()
