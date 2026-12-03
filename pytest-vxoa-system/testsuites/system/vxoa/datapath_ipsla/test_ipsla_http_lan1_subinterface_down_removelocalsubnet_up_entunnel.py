import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_lan1_subinterface_down_removelocalsubnet_up_entunnel,
    pytest.mark.skip()
]
class TestIpslaHTTPLan1SubInterfaceDownRemoveLocalSubnetUpENTunnel(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41974: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan1:X , { Ka,up threshold,dn threshold ,interval} = defaults, down action= removal local subnets ,up-action=enable tunnel
    author: ytan
    """

    def init(self):
        """
       ip-tracking action DN_ACTION_subnet-rmv_4 attributes type=subnet-rmv;port-name=lan1
       ip-tracking action UP_ACTION_tun-up_5 attributes type=tun-up;tun-alias=test_pt
       ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=UP_ACTION_tun-up_5;dn-action=DN_ACTION_subnet-rmv_4;interval=30
       ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=30;ka=30;up-thresh=2;dn-thresh=3;port-name=lan1
        """
        self.attributes_type = self.drive_data['attributes_type'][0]
        self.action_port = self.drive_data['action_port_http'][6]
        self.dn_action = self.drive_data['dn_action'][12]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][1]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][1]
        self.up_action = self.drive_data['up_action'][5]
        self.monitor_port = self.drive_data['action_port_http'][6]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "test_pt"
        self.sess = self.spsessions[0]
        self.sub_interface_ip = self.tb_para['vxa-lan1-ip'][:-2] + '12'
        self.route_sess = self.tga2['tgsess']

    def before(self):
        self.createPassthroughTunnel(self.spsessions[0], from_ip=self.tb_para['vxa-lan1-ip'], to_ip="0.0.0.0")
        self.configNexthopForSubLan(self.sps[0], eth1_ip=self.tb_para['tga2-eth1'], interface_name='lan1')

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
        for i in range(30):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.sub_interface_ip + "/32"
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

    def test_ipsla_http_lan1_subinterface_down_removelocalsubnet_up_entunnel(self):
        self.systemVxoaIPSLATemp()

    def tearDown_Case(self):
        self.unConfigNexthopForSubLan(self.sps[0], eth1_ip=self.tb_para['tga2-eth1'], interface_name='lan1')
