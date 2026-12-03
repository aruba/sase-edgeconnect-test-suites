import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_mgmt0_down_dissubnet_up_defaultsubnet
]
class TestIpslaHTTPMgmt0DownDisSubnetUpDefaultSubnet(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41992: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =mgmt0 , { Ka,up threshold,dn threshold ,interval} = defaults, down action= disable subnet sharing, up action =default subnet action
    author: ytan
    """

    def init(self):
        """

        """
        self.attributes_type = self.drive_data['attributes_type'][2]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][3]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][2]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[0]
        self.beyond899 = compareApplianceVersion(self.spsessions[0], "8.9.9")

    def before(self):
        # Check if host-ip configured on appliance
        applianceCliToShell(self.sess)
        output = self.sess.execute("cat /etc/hosts")
        if "www.tgaaswebserver.com" in output:
            pass
        else:
            self.step.genStep("Modify appliance /etc/hosts file.")
            self.sess.execute("echo '%s www.tgaaswebserver.com' >> /etc/hosts" % self.tga['mgmt_addr'])
            self.sess.execute("cat /etc/hosts")

        self.url = 'www.tgaaswebserver.com'
        applianceShellToCli(self.sess)

        #Check if there is tunnel up
        response = self.sess.execute("show tunnel summary")
        count = response.count("Up - Active")
        if count < 1:
            resetTunnel(self.spsessions, self.sps)
            self.tCli.verifyTunnelsUpCount(self.spsessions[0], 2)

        if self.beyond899:
            self.url = self.tga['mgmt_addr']

    def checkDownResults(self):
        for i in range(60):
            response = self.spsessions[1].execute("show subnet learned")
            metric = self.getMetric(response)
            if len(metric) > 0:
                time.sleep(2)
            else:
                self.step.genStep('"disable subnet sharing" works well.')
                return
        assert_true(False, "disable subnet sharing failed")

    def checkUpResults(self):
        for i in range(60):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.tb_para['vxa-wan0-ip'][:-2] + '0/24'
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip():
                    self.step.genStep("The specified IP %s has been restored to subnet list" % spa_prefix_len)
                    return
            time.sleep(2)
        assert_true(False, "Restore subnet failed")

    def configureRoute(self, status=True):
        if status:
            self.route_sess.execute("service httpd start")
        else:
            self.route_sess.execute("service httpd stop")

    def test_ipsla_http_mgmt0_down_dissubnet_up_defaultsubnet(self):
        self.systemVxoaIPSLATemp()
