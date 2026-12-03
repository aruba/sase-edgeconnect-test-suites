import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_wan0_down_distunnel_up_entunnel_together_ping
]
class TestIpslaHTTPWan0DownDisTunnelUpENTunnelTogetherPing(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-42035: Ping IPSLA is up and HTTP ping IPSLA is down, verify Passthrough tunnel goes down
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
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action_http'][0]
        self.monitor_port = self.drive_data['monitor_port'][1]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "test_pt"
        self.sess = self.spsessions[0]
        self.route_sess = self.wanemsessions[0]

    def configHTTPIPSLA(self):
        self.step.genStep('Add IP SLA rules for HTTP Ping monitor and Ping monitor on appliance.')
        json_data = {
            "MGR_ip-monitor_12": {
                "mgrName": "MGR_ip-monitor_12",
                "operation": {
                    "OPR_ip-monitor_13": {
                        "type": "ip-monitor",
                        "ip-monitor-ip": self.tb_para['tga1-eth1'],
                        "ka": "3",
                        "up-thresh": 3,
                        "dn-thresh": "3",
                        "port-name": "lan0"
                    }
                },
                "upAction": {
                    "UP_ACTION_tun-up_15": {
                        "type": "tun-up",
                        "tun-alias": self.pt_name
                    }
                },
                "downAction": {
                    "DN_ACTION_tun-dn_14": {
                        "type": "tun-dn",
                        "tun-alias": self.pt_name
                    }
                },
                "enable": True,
                "enabeStr": "Yes",
                "comment": "",
                "interval": "1",
                "gms_marked": False
            },
            "MGR_http-monitor_7": {
                "operation": {
                    "OPR_http-monitor_8": {
                        "type": "http-monitor",
                        "http-monitor-url": self.url,
                        "http-timeout": "50",
                        "ka": "10",
                        "up-thresh": "2",
                        "dn-thresh": "2",
                        "port-name": "wan0"
                    }
                },
                "upAction": {
                    "UP_ACTION_tun-up_10": {
                        "type": "tun-up",
                        "tun-alias": self.pt_name
                    }
                },
                "downAction": {
                    "DN_ACTION_tun-dn_9": {
                        "type": "tun-dn",
                        "tun-alias": self.pt_name
                    }
                },
                "enable": True,
                "comment": "",
                "interval": "10",
                "gms_marked": False
            }
        }
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[0])
        self.step.genStep("Create IPSLA Response: %s" % ret)

    def before(self):
        self.createPassthroughTunnel(self.spsessions[0], from_ip=self.tb_para['vxa-wan0-ip'], to_ip="0.0.0.0")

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
        self.__checkIPSLAStateUp()
        for i in range(30):
            response = self.sess.execute("show tunnel %s summary" % self.pt_name)
            count = response.count("Up - Active")
            if count == 1:
                self.step.genInfo("Tunnels resotre to up/active.")
                return
            else:
                time.sleep(2)
        assert_true(False, 'Enable tunnel failed.')

    def __getIPTrackingStatus(self):
        response = self.sess.execute("show ip-tracking ipsla-ip-debug")
        # response = self.sess.execute("show ip-tracking manager")
        lines = response.splitlines()
        status = {}
        for line in lines:
            if ":" in line and "State" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()

        return status

    def __checkIPSLAStateUp(self, loop=40):
        for i in range(loop):
            self.step.genInfo('Loop [%s]----Verify Oper Status to be Up' % i)
            status = self.__getIPTrackingStatus()
            if "State" in status and status['State'] == 'UP' or "Final State" in status and status['Final State'] == 'UP':
                self.step.genInfo("Oper Status is Up now")
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Up over %d times." % loop)

    def tearDown_Case(self):
        self.removeAllIPSLA()

    def test_ipsla_http_wan0_down_distunnel_up_entunnel_together_ping(self):
        self.systemVxoaIPSLATemp()
