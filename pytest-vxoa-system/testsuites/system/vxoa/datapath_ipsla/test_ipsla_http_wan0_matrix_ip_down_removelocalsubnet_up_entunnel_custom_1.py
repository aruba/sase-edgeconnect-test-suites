import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_wan0_matrix_ip_down_removelocalsubnet_up_entunnel_custom_1
]
class TestIpslaHTTPWan0MatrixIPDownRemoveLocalSubnetUpENTunnelCustom(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-42016: complete matrix for  HTTP Ping,ip-URL=www.XYZ.com;select-interface=wan0;interval=0/1 sec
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
        self.keep_alive_interval = 1
        self.mark_up_after_x_succeed = 10
        self.mark_down_after_x_Failed = 10
        self.monitor_sampling_interval = 1
        # It is not reasonable to configure http server on lan side when use wan0 monitor: VXOA-48582: IPSLA HTTP configures web server on lan site doesn't work on Yocto image
        self.url = (lab_credentials.get('ip_1076'))
        self.route_sess = self.wanemsessions[0]

    def before(self):
        self.createPassthroughTunnel(self.spsessions[0], from_ip=self.tb_para['vxa-wan0-ip'], to_ip=("0.0.0.0"))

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
                        "type": self.drive_data['attributes_type'][0],
                        "tun-alias": self.pt_name,
                        "port-name": self.action_port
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

    def checkDownResults(self):
        response = self.spsessions[1].execute("show subnet learned")
        lines = response.splitlines()
        lines_count = len(lines)
        spa_prefix_len = self.tb_para['vxa-wan0-ip'][:-2] + '0/24'
        is_find = False
        for i in range(lines_count):
            if spa_prefix_len in lines[i].strip():
                self.step.genStep("IP SLA rule doesn't work")
                is_find = True
                break
        assert_false(is_find, "The specified IP %s didn't remove from subnet list" % spa_prefix_len)

    def checkUpResults(self):
        response = self.sess.execute("show tunnel %s summary" % self.pt_name)
        count = response.count("Up - Active")
        if count == 1:
            self.step.genInfo("Tunnels resotre to up/active.")
        else:
            assert_true(False, 'Enable tunnel failed.')

    def test_ipsla_http_wan0_matrix_ip_down_removelocalsubnet_up_entunnel_custom_1(self):
        self.systemVxoaIPSLATemp()

    def tearDown_Case(self):
        self.reboot()

    def configureRoute(self, status=True):
        if status:
            self.route_sess.execute("service httpd start")
        else:
            self.route_sess.execute("service httpd stop")
