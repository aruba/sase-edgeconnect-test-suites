import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_wan0_subinterface_down_advsubnet_up_defaultsubnet
]
class TestIpslaHTTPWan0SubInterfaceDownAdvSubnetUpDefaultSubnet(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41931: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =wan0:X , { Ka,up threshold,dn threshold ,interval} = defaults, down action= advertise subnets ,up-action=default subnet action
    author: ytan
    """

    def init(self):
        """
        """
        self.attributes_type = self.drive_data['attributes_type'][6]
        self.action_port = self.drive_data['action_port_http'][3]
        self.dn_action = self.drive_data['down_action_http'][2]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][1]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][1]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port_http'][3]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[0]
        self.sub_interface_ip = self.tb_para['vxa-wan0-ip'][:-2] + '12'
        self.sub_interface_subnet = (lab_credentials.get('ip_1075') + "/24")
        self.route_sess = self.wanemsessions[0]

    def before(self):
        self.configNexthopForSubLan(self.sps[0], eth1_ip=self.tb_para['wanem1-eth1'], interface_name='wan0')
        #Check if there is tunnel up
        response = self.sess.execute("show tunnel summary")
        count = response.count("Up - Active")
        if count < 1:
            resetTunnel(self.spsessions, self.sps)
            self.tCli.verifyTunnelsUpCount(self.spsessions[0], 2)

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
                "upAction": self.up_action,
                "downAction": {
                    self.dn_action: {
                        "type": self.drive_data['attributes_type'][6],
                        "port-name": self.action_port,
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
        for i in range(60):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.sub_interface_ip + "/32"
            find = False
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip() or self.sub_interface_subnet in lines[i].strip():
                    find = True
                    return
            time.sleep(2)
        assert_true(False, "Subnet %s is not learned by peer appliance." % spa_prefix_len)

    def checkUpResults(self):
        for i in range(60):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            find = False
            spa_prefix_len = self.sub_interface_ip + "/32"
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip():
                    time.sleep(2)
                    find = True
                    break
            if not find:
                return
        assert_true(False, "Restore subnet failed")

    def tearDown_Case(self):
        self.unConfigNexthopForSubLan(self.sps[0], eth1_ip=self.tb_para['wanem1-eth1'], interface_name='wan0')
        self.reboot()

    def test_ipsla_http_wan0_subinterface_down_advsubnet_up_defaultsubnet(self):
        self.systemVxoaIPSLATemp()
