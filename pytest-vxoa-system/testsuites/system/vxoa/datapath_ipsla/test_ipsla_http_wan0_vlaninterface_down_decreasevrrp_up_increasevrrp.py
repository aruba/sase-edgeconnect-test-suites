import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_mini,
    pytest.mark.test_ipsla_http_wan0_vlaninterface_down_decreasevrrp_up_increasevrrp
]
class TestIpslaHTTPWan0VlaninterfaceDownDecreaseVRRPUpIncreaseVRRP(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41925: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =wan0.X , { Ka,up threshold,dn threshold ,interval} = defaults, down action= decrease vrrp priority ,up-action=increase vrrp priority
    author: ytan
    """

    def init(self):
        """

        """
        self.attributes_type = self.drive_data['attributes_type'][0]
        self.action_port = self.drive_data['action_port_http'][1]
        self.dn_action = self.drive_data['down_action_http'][1]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action_http'][1]
        self.monitor_port = self.drive_data['monitor_port_http'][1]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.delta = 10
        self.default_prio = 128
        self.sess = self.spsessions[0]
        self.vlan_interface_ip = self.tb_para['vxa-wan0-vlan-ip']
        self.route_sess = self.wanemsessions[0]

    def before(self):
        self.configNexthopForVLan(self.sps[0], eth1_ip=self.tb_para['wanem1-eth1-vlan-ip'], interface_name='wan0')
        self.step.genStep('Configure VRRP on appliance.')
        # vrrp_cmds = ["interface wan0.%s vrrp 11 ip %s11" % (
        # self.tb_para['vxa-wan0-vlan-id'], self.tb_para['vxa-wan0-vlan-ip'][:-2]),
        #              "interface lan0 vrrp 10 ip %s11" % self.tb_para['vxa-lan0-ip'][:-2],
        #              "interface wan0.%s vrrp 11 admin up" % self.tb_para['vxa-wan0-vlan-id'],
        #              "interface lan0 vrrp 10 admin up"
        #     , "interface wan0.%s vrrp 11 priority %d" % (self.tb_para['vxa-wan0-vlan-id'], self.default_prio),
        #              "interface lan0 vrrp 10 priority %d" % self.default_prio]

        vrrp_cmds = ["interface %s.%s vrrp 11 ip %s11" % (
            self.wan0,self.tb_para['vxa-wan0-vlan-id'], self.tb_para['vxa-wan0-vlan-ip'][:-2]),
                     "interface %s vrrp 10 ip %s11" % (self.lan0,self.tb_para['vxa-lan0-ip'][:-2]),
                     "interface %s.%s vrrp 11 admin up" % (self.wan0,self.tb_para['vxa-wan0-vlan-id']),
                     "interface %s vrrp 10 admin up" % (self.lan0)
            , "interface %s.%s vrrp 11 priority %d" % (self.wan0,self.tb_para['vxa-wan0-vlan-id'], self.default_prio),
                     "interface %s vrrp 10 priority %d" % (self.lan0,self.default_prio)]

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
                        "inc": str(self.delta)
                    }
                },
                "downAction": {
                    self.dn_action: {
                        "type": self.drive_data['attributes_type'][3],
                        "port-name": self.action_port,
                        "dec": str(self.delta)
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
            if int(down_prio) == int(self.up_prio) - self.delta:
                self.step.genInfo('The default prio is %d, then now the current prio is %s'% (self.default_prio, down_prio))
                self.step.genStep('Decrease vrrp prio works well.')
                return
            else:
                time.sleep(2)
        assert_true(False, "Decrease vrrp prio works failed.")

    def checkUpResults(self):
        for i in range(30):
            self.up_prio = self.getVRRPstatus(self.action_port)
            if int(self.up_prio) >= self.default_prio:
                self.step.genInfo('The default prio is %d, then now the current prio is %s, they are same.' % (self.default_prio, self.up_prio))
                self.step.genStep('VRRP prio restore.')
                return
            else:
                time.sleep(2)
        assert_true(False, "VRRP prio restore failed.")

    def tearDown_Case(self):
        self.step.genInfo("Remove vrrp on appliance")
        self.sess.execute("no interface %s.%s vrrp 11" % (self.wan0,self.tb_para['vxa-wan0-vlan-id']))
        self.sess.execute("no interface %s vrrp 10" % (self.lan0))
        self.unConfigNexthopForVLan(self.sps[0], eth1_ip=self.tb_para['wanem1-eth1-vlan-ip'], interface_name=self.wan0)

    def test_ipsla_http_wan0_vlaninterface_down_decreasevrrp_up_increasevrrp(self):
        self.systemVxoaIPSLATemp()
