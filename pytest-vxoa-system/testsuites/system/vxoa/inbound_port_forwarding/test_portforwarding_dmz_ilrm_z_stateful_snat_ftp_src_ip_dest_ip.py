import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline,
    pytest.mark.test_portforwarding_dmz_ilrm_stateful_snat_ftp_src_ip_dest_ip,
    pytest.mark.skip()
]
class TestPortForwardingDMZILRMStatefulSnatFTPSrcIPDestIP(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-48115 - Verify DMZ with FTP connections.
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.system_mod = 'inline'
        self.ssl_dir = "/root/lyang"
        self.ftp_path = ('ftp://' + lab_credentials.get('ip_0882') + '/pub/')
        self.ftp_remote_path = '/var/ftp/pub/'
        self.ftp_test_file_name = 'ftp_test_file'
        self.ftp_test_file = '%s%s' % (self.ftp_remote_path, self.ftp_test_file_name)
        self.ftp_test_file_content = time.time()

    def before(self):
        # system mode: bridge, inline
        sys_info = getSystemInfo(self.spsessions[self.sps_num])
        if self.system_mod not in sys_info['System Mode']:
            self.changeApplianceMode(sps_num=self.sps_num, tgsession=self.tgsession, dest_mode=self.system_mod)
        else:
            self.configureTG()
        # self.tg_ip is set after config TG
        self.tg_ip = self.tgsession.execute(
            "ip addr show eth2 |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'")
        self.port_configuration = [
            {
                "srcSubnet": "%s/32" % self.wanem_ip,
                "destSubnet": "%s/32" % self.tg_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]

    def verifyFTP(self):
        self.tgsession.execute("rm -rf %s" % self.ftp_test_file)
        self.tgsession.execute("echo %s > %s" % (self.ftp_test_file_content, self.ftp_test_file))
        self.step.genInfo('Remove local ftp_test_file')
        self.wanemsession.execute("rm -rf %s" % self.ftp_test_file_name)
        self.wanemsession.execute("lftp -e \"set -a;open %s;get %s;quit\" -u anonymous,guest -d" % (self.ftp_path, self.ftp_test_file_name))
        content = self.wanemsession.execute("cat %s" % self.ftp_test_file_name)
        self.step.genInfo('Expected:%s; Actual:%s' % (self.ftp_test_file_content, content))
        assert_true(str(self.ftp_test_file_content) == content)

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        self.before()

        self.configure_security_mode(sps_num=self.sps_num)
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration)
        self.step.genInfo("Sleep 30s")
        time.sleep(30)
        self.verifyFTP()

        self.after()

    def tearDown_Case(self):
        self.wanemsession.execute("killall openssl")
        self.tgsession.execute("killall openssl")

    def test_portforwarding_dmz_ilrm_stateful_snat_ftp_src_ip_dest_ip(self):
        self.systemInboundPortForwardingDMZTemp()
