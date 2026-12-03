import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_lan1_subinterface_down_increasevrrp_up_decreasevrrp,
    pytest.mark.skip()
]
class TestIpslaHTTPLan1VlaninterfaceDownIncreaseVRRPUpDecreaseVRRP(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41976: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan1:X , { Ka,up threshold,dn threshold ,interval} = defaults, down action= increase vrrp priority ,up-action=decrease vrrp priority
    author: ytan
    """

    def init(self):
        """

        """
        self.attributes_type = self.drive_data['attributes_type'][0]
        self.action_port = self.drive_data['action_port_http'][4]
        self.dn_action = self.drive_data['down_action_http'][1]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action_http'][1]
        self.monitor_port =self.drive_data['action_port_http'][6]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.delta = 10
        self.default_prio = 128
        self.sess = self.spsessions[0]
        self.sub_interface_ip = self.tb_para['vxa-lan1-ip'][:-2] + '12'
        self.route_sess = self.tga2['tgsess']

    def before(self):
        self.configNexthopForSubLan(self.sps[0], eth1_ip=self.tb_para['tga2-eth1'], interface_name='lan1')
        self.step.genStep('Configure VRRP on appliance.')
        vrrp_cmds = ["interface lan1 vrrp 11 ip %s11" % self.tb_para['vxa-lan1-ip'][:-2], "interface wan1 vrrp 10 ip %s11" % self.tb_para['vxa-wan1-ip'][:-2], "interface lan1 vrrp 11 admin up", "interface wan1 vrrp 10 admin up"
                     ,"interface lan1 vrrp 11 priority %d" % self.default_prio, "interface wan1 vrrp 10 priority %d" % self.default_prio]
        for cmd in vrrp_cmds:
            self.sess.execute(cmd)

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
                        "type": self.drive_data['attributes_type'][3],
                        "port-name": self.action_port,
                        "dec": str(self.delta)
                    }
                },
                "downAction": {
                    self.dn_action: {
                        "type": self.drive_data['attributes_type'][3],
                        "port-name": self.action_port,
                        "inc": str(self.delta)
                    }
                },
                "enable": True,
                "comment": "",
                "interval": str(self.monitor_sampling_interval),
                "gms_marked": False
            }
        }
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[0])
        self.step.genStep("Create IPSLA Response: %s" % ret)

    def checkDownResults(self):
        for i in range(30):
            down_prio = self.getVRRPstatus(self.action_port)
            # VXOA-44401: VRRP priority manipulation after an IPSLA OPER state change is wrong
            if int(down_prio) == self.default_prio:
                self.step.genInfo('The default prio is %d, then now the current prio is %s, they are same.' % (
                self.default_prio, down_prio))
                self.step.genStep('VRRP prio restore.')
                return
            else:
                time.sleep(2)
        assert_true(False, "VRRP prio restore failed.")

    def checkUpResults(self):
        for i in range(30):
            up_prio = self.getVRRPstatus(self.action_port)
            if int(up_prio) == self.default_prio - self.delta:
                self.step.genInfo('The default prio is %d, then now the current prio is %s' % (self.default_prio, up_prio))
                self.step.genStep('Decrease vrrp prio works well.')
                return
            else:
                time.sleep(2)
        assert_true(False, "Decrease vrrp prio works failed.")

    def tearDown_Case(self):
        self.step.genInfo("Remove vrrp on appliance")
        self.sess.execute("no interface lan1 vrrp 11")
        self.sess.execute("no interface wan1 vrrp 10")
        self.unConfigNexthopForSubLan(self.sps[0], eth1_ip=self.tb_para['tga2-eth1'], interface_name='lan1')

    def test_ipsla_http_lan1_subinterface_down_increasevrrp_up_decreasevrrp(self):
        self.systemVxoaIPSLATemp()
