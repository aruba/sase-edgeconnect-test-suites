import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_lan0_proxy_addr_down_increasevrrp_up_defaultvrrp
]
class TestIpslaHTTPLan0ProxyAddrDownIncreaseVRRPUpDefaultVRRP(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-42027: Verify HTTP ping with proxy address
    author: ytan
    This test case requirement: Install squid on wamem1, proxy port is default 3128
    Configure http ping proxy ip to wanem1 mgmt address
    """

    def init(self):
        """

        """
        self.attributes_type = self.drive_data['attributes_type'][0]
        self.action_port = self.drive_data['action_port'][0]
        self.dn_action = self.drive_data['down_action_http'][1]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][1]
        self.monitor_port = self.drive_data['monitor_port'][0]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.delta = 10
        self.default_prio = 128
        self.sess = self.spsessions[0]
        self.url = lab_credentials.get('ipsla_host')
        self.proxy_sess = self.wanemsessions[0]
        self.proxy = self.drive_data['proxy_ip'][0]
        self.port = "3128"

    def before(self):
        self.configNexthopForLan(self.sps[0], eth1_ip=self.tb_para['tga1-eth1'], interface_name='lan0')
        self.step.genStep('Configure VRRP on appliance.')
        vrrp_cmds = ["interface lan0 vrrp 11 ip %s11" % self.tb_para['vxa-lan0-ip'][:-2], "interface wan0 vrrp 10 ip %s11" % self.tb_para['vxa-wan0-ip'][:-2], "interface lan0 vrrp 11 admin up", "interface wan0 vrrp 10 admin up"
                     ,"interface lan0 vrrp 11 priority %d" % self.default_prio, "interface wan0 vrrp 10 priority %d" % self.default_prio]
        for cmd in vrrp_cmds:
            self.sess.execute(cmd)

        self.proxy_sess.execute("service squid start")

    def configHTTPIPSLA(self):
        self.step.genStep('Add IP SLA rule for HTTP Ping monitor on appliance.')
        json_data = {
            self.mgr_http_monitor: {
                "mgrName": self.mgr_http_monitor,
                "operation": {
                    self.opr_http_monitor: {
                        "type": "http-monitor",
                        "http-monitor-url": self.url,
                        "proxyAddress": self.proxy,
                        "proxyPort": self.port,
                        "http-timeout": str(self.http_request_timeout),
                        "ka": str(self.keep_alive_interval),
                        "up-thresh": self.mark_up_after_x_succeed,
                        "dn-thresh": self.mark_down_after_x_Failed,
                        "port-name": self.monitor_port
                    }
                },
                "upAction": self.up_action,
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
            up_prio = self.getVRRPstatus(self.action_port)
            if int(up_prio) == self.default_prio + self.delta:
                self.step.genInfo('The default prio is %d, then now the current prio is %s'% (self.default_prio, up_prio))
                self.step.genStep('Decrease vrrp prio works well.')
                return
            else:
                time.sleep(2)
        assert_true(False, "Decrease vrrp prio works failed.")

    def checkUpResults(self):
        for i in range(30):
            down_prio = self.getVRRPstatus(self.action_port)
            if int(down_prio) == self.default_prio:
                self.step.genInfo('The default prio is %d, then now the current prio is %s, they are same.' % (self.default_prio, down_prio))
                self.step.genStep('VRRP prio restore.')
                return
            else:
                time.sleep(2)
        assert_true(False, "VRRP prio restore failed.")

    def tearDown_Case(self):
        self.step.genInfo("Remove vrrp on appliance")
        self.sess.execute("no interface lan0 vrrp 11")
        self.sess.execute("no interface wan0 vrrp 10")

    def test_ipsla_http_lan0_proxy_addr_down_increasevrrp_up_defaultvrrp(self):
        self.systemVxoaIPSLATemp()

    def configureRoute(self, status=True):
        if status:
            self.proxy_sess.execute("service squid start")
            time.sleep(45)
            squid_status_res1 = self.proxy_sess.execute("service squid status")
            self.step.genInfo("Squid status: %s" % squid_status_res1)
            squid_status_res2 = self.proxy_sess.execute("ps -ef | grep squid")
            self.step.genInfo("Squid process: %s" % squid_status_res2)
        else:
            self.proxy_sess.execute("service squid stop")
            time.sleep(45)
            squid_status_res1 = self.proxy_sess.execute("service squid status")
            self.step.genInfo("Squid status: %s" % squid_status_res1)
            squid_status_res2 = self.proxy_sess.execute("ps -ef | grep squid")
            self.step.genInfo("Squid process: %s" % squid_status_res2)