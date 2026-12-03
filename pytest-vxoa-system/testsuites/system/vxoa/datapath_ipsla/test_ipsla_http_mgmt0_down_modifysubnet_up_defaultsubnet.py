import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_mgmt0_down_modifysubnet_up_defaultsubnet
]
class TestIpslaHTTPMgmt0DownModifySubnetUpDefaultSubnet(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41993: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =mgmt0 , { Ka,up threshold,dn threshold ,interval} = defaults, down action= modify subnet metric, up-action =default subnet action
    author: ytan
    """

    def init(self):
        """

        """
        self.attributes_type = self.drive_data['attributes_type'][1]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][2]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][2]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.sess = self.spsessions[0]
        self.delta = 8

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

        response = self.sess.execute("show tunnel summary")
        count = response.count("Up - ")
        if count < 1:
            resetTunnel(self.spsessions, self.sps)

    def checkDownResults(self):
        response = self.spsessions[1].execute("show subnet learned")
        metric = re.findall(r'\d+.*?:.*?(\d+)', response)
        for i in range(len(metric)):
            metric_current = self.metric_default + self.delta
            if int(metric[i]) != metric_current:
                assert_true(False, '"modify subnet metric" does not work.')

        self.step.genStep('"modify subnet metric" works well.')

    def checkUpResults(self):
        response = self.spsessions[1].execute("show subnet learned")
        metric = re.findall(r'\d+.*?:.*?(\d+)', response)
        for i in range(len(metric)):
            metric_current = self.metric_default
            if int(metric[i]) != metric_current:
                assert_true(False, '"modify subnet metric" is not restored.')

        self.step.genStep('subnet metric is restored, "modify subnet metric" works well.')

    def configureRoute(self, status=True):
        if status:
            self.route_sess.execute("service httpd start")
        else:
            self.route_sess.execute("service httpd stop")

    def test_ipsla_http_mgmt0_down_modifysubnet_up_defaultsubnet(self):
        self.systemVxoaIPSLATemp()
