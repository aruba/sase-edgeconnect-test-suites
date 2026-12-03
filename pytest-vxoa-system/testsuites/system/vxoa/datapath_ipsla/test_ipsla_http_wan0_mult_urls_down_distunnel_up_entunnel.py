import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_wan0_mult_urls_down_distunnel_up_entunnel
]
class TestIpslaHTTPWan0MultUrlsDownDisTunnelUpEnTunnel(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-42024: Verify HTTPS ping with multiple URLs.
    author: ytan
    """

    def init(self):
        """
        ip-tracking action DN_ACTION_subnet-adv_4 attributes type=tun-up;tun-alias=pt_test
        ip-tracking action UP_ACTION_tun-dn_10 attributes type=tun-dn;tun-alias=pt_test
        ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=UP_ACTION_tun-dn_10;dn-action=DN_ACTION_subnet-adv_4;interval=60
        ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=60;ka=90;up-thresh=2;dn-thresh=3;port-name=lan0
        """
        self.attributes_type = self.drive_data['attributes_type'][5]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action_http'][0]
        self.monitor_port = self.drive_data['monitor_port'][1]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[0]
        self.route_sess = self.wanemsessions[0]
        self.url = "https://%s, https://www.baidu.com" % lab_credentials.get('ipsla_host')

    def before(self):
        self.createPassthroughTunnel(self.spsessions[0], from_ip=self.tb_para['vxa-wan0-ip'], to_ip="0.0.0.0")

    def configHTTPIPSLA(self):
        json_data = {}
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[0])
        self.step.genStep("Remove all IPSLA by Appliance Response: %s" % ret)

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
                        "type": self.drive_data['attributes_type'][4],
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
        self.step.genStep("Create IPSLA by GMS Response: %s" % ret)


    def checkDownResults(self):
        for i in range(20):
            self.step.genInfo("Check IPSLA Down results.")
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
        for i in range(20):
            self.step.genInfo("Check IPSLA up results.")
            response = self.sess.execute("show tunnel %s summary" % self.pt_name)
            count = response.count("Up - Active")
            if count == 1:
                self.step.genInfo("Tunnels resotre to up/active.")
                return
            else:
                time.sleep(2)
        assert_true(False, 'Enable tunnel failed.')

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
                if "Final State" in status and status['Final State'] == 'UP':
                    self.step.genInfo("Oper Status is Up now")
                    num = num + 1
                else:
                    time.sleep(5)
            if num == 2:
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Up over %d times." % loop)

    def checkIPSLAStateDown(self, loop=40):
        num = 0
        for i in range(loop):
            num = 0
            self.step.genInfo('Loop [%s]----Verify Oper Status to be Down' % i)
            status_list = self.getIPTrackingStatus()
            self.step.genInfo("Oper Status: %s" % str(status_list))
            for status in status_list:
                if "Final State" in status and status['Final State'] == 'DOWN':
                    self.step.genInfo("Oper Status is DOWN now")
                    num = num + 1
                else:
                    time.sleep(5)
            if num == 2:
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not DOWN over %d times." % loop)

    def test_ipsla_http_wan0_mult_urls_down_distunnel_up_entunnel(self):
        self.systemVxoaIPSLATemp()
