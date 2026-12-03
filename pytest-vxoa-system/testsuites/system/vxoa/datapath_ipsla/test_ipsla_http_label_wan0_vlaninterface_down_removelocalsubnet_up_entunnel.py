import pytest
import lab_credentials
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http_offshore2,
    pytest.mark.test_ipsla_http_label_wan0_vlaninterface_down_removelocalsubnet_up_entunnel
]
class TestIpslaHTTPLabelWan0VlanInterfaceDownRemoveLocalSubnetUpENTunnel(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41921: set monitor type= HTTP Ping, URL =www.XYZ.com , interface = Lable (wan0.X)  , { Ka,up threshold,dn threshold ,interval} = defaults, down action= removal local subnets ,up-action=enable tunnel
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
        self.action_port = self.drive_data['monitor_label'][0]
        self.dn_action = self.drive_data['dn_action'][12]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][1]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][1]
        self.up_action = self.drive_data['up_action'][5]
        self.monitor_port = self.drive_data['monitor_label'][0]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "test_pt"
        self.sess = self.spsessions[2]
        self.vlan_interface_ip = (lab_credentials.get('ip_0897'))
        self.route_sess = self.wanemsessions[1]

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['offshore2-tga', 'offshore2-tgb'], params_match_rule = 'full')
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b'),
            ApMgmGlobals.getApplianceByIndex('c')
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tunnel_names = []

        self.url = lab_credentials.get('ipsla_host')
        self.testbed_eth0_gateway = (lab_credentials.get('ip_0543'))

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
        self.init()

    def before(self):
        self.createPassthroughTunnel(self.sess, from_ip=self.tb_para['SP3_APPIP'], to_ip=("0.0.0.0"))
        self.tb_para['vxa-wan0-vlan-id'] = self.tb_para['SP3_VLANID']
        self.tb_para['vxa-wan0-vlan-ip'] = self.tb_para['SP3_VLANIP']
        self.configureVlanOnWanem(self.wanemsessions[1],'87','eth1',self.tb_para['WANEM2_ETH1_VLANIP'],self.vlan_interface_ip)
        self.configNexthopForVLan(self.sps[2], eth1_ip=self.tb_para['WANEM2_ETH1_VLANIP'], interface_name='wan0', label=self.drive_data['monitor_label'][1])

    def configHTTPIPSLA(self):
        self.step.genStep('Add IP SLA rule for HTTP Ping monitor on appliance.')
        json_data = {
            self.mgr_http_monitor: {
                "operation": {
                    self.opr_http_monitor: {
                        "type": "http-monitor",
                        "http-monitor-url": self.url,
                        "http-timeout": str(self.http_request_timeout),
                        "ka": str(self.keep_alive_interval),
                        "up-thresh": str(self.mark_up_after_x_succeed),
                        "dn-thresh": str(self.mark_down_after_x_Failed),
                        "port-label": self.monitor_port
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
                        "port-label": self.action_port
                    }
                },
                "enable": True,
                "comment": "",
                "interval": str(self.monitor_sampling_interval),
                "gms_marked": False
            }
        }
        #{"MGR_http-monitor_7":{"operation":{"OPR_http-monitor_8":{"type":"http-monitor","http-monitor-url":"www.google.com","http-timeout":"5","ka":"30","up-thresh":"2","dn-thresh":"1","port-label":"LTE"}},"upAction":{"UP_ACTION_tun-up_10":{"type":"tun-up","tun-alias":"test_pt"}},"downAction":{"DN_ACTION_subnet-rmv_9":{"type":"subnet-rmv","port-label":"LTE"}},"enable":true,"comment":"","interval":"30","gms_marked":false}}
        self.step.genStep("Create IPSLA Response: %s" % str(json_data))
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[2])
        self.step.genStep("Create IPSLA Response: %s" % ret)

    def checkDownResults(self):
        for i in range(30):
            response = self.sess.execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.tb_para['vxa-wan0-vlan-ip'][:-2] + '0/24'
            is_find = False
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip():
                    self.step.genStep("IP SLA rule doesn't work")
                    is_find = True
                    time.sleep(2)
                    break
            if not is_find:
                return
        assert_false(True, "The specified IP %s didn't remove from subnet list" % spa_prefix_len)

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

    def test_ipsla_http_label_wan0_vlaninterface_down_removelocalsubnet_up_entunnel(self):
        self.systemVxoaIPSLATemp()


    def configureVlanOnWanem(self, wanem_sess, vlan_id, wanem_vlan_int, wanem_vlan_ip, sp_vlan_ip):
        self.step.genStep("Configure vlan %s for %s interface on wanem" % (vlan_id, wanem_vlan_int))
        wanem_sess.execute('sudo modprobe 8021q')
        wanem_sess.execute('lsmod | grep 8021q')
        wanem_sess.execute('sudo vconfig add %s %s' % (wanem_vlan_int, vlan_id))
        wanem_sess.execute('ifconfig %s.%s %s/24 up' % (wanem_vlan_int, vlan_id, wanem_vlan_ip))
        for ip in sp_vlan_ip:
            self.step.genStep("Add static route on Wanem")
            wanem_sess.execute('route add %s gw %s %s.%s' % (ip, wanem_vlan_ip, wanem_vlan_int, vlan_id))

    def tearDown(self):
        try:
            self.tearDown_Case()
            self.step.genStep('Restore all settings.')
            self.deleteIPSLARule()
            self.route_sess.execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
            self.wanemsessions[0].execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
            self.wanemsessions[1].execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
            time.sleep(5)
            self.unConfigNexthopForVLan(self.sps[2], eth1_ip=self.tb_para['WANEM2_ETH1_VLANIP'], interface_name='wan0')
            time.sleep(5)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
