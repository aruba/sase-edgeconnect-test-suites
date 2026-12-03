import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline_mini,
    pytest.mark.test_portforwarding_dmz_ilrm_stateful_https_src_ip_dest_ip
]
class TestPortForwardingDMZILRMStatefulHttpsSrcIPDestIP(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-45428 - Verify DMZ with HTTP connections.
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[2]
        self.system_mod = 'inline'
        self.ssl_dir = "/root/lyang"
        self.crt_file = 'csr.pem'
        self.key_file = 'key.pem'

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


    def prepareCertificate(self):
        self.step.genStep('Generate SSL certificate and key file with openSSL command "openssl req -x509 -sha1 -nodes -days 365 -newkey rsa:2048 -keyout key.pem -out csr.pem" and load the cert and key file to the appliances.')
        self.wanemsession.execute("mkdir %s" % self.ssl_dir)
        self.wanemsession.execute("cd %s" % self.ssl_dir)
        self.wanemsession.execute("rm -rf *")

        self.wanemsession.execute('openssl req -x509 -sha1 -nodes -days 3650 -newkey rsa:2048 -keyout key.pem -out csr.pem -subj "/C=US/ST=CA/O=Ecorg Systems/CN=server-tga/emailAddress=<redacted-email>"')

        self.wanemsession.execute("ls -lt *.pem")

        self.step.genStep('The general pre-requisites of the above section are adhered.')
        self.step.genInfo("sshpass -p %s scp root@%s:%s/*.pem ./" % (lab_credentials.get('root_password'), self.wanemsession.session["mgmt_addr"], self.ssl_dir))
        self.tgsession.execute("sshpass -p %s scp root@%s:%s/*.pem ./" % (lab_credentials.get('root_password'), self.wanemsession.session["mgmt_addr"], self.ssl_dir), timeout=200)

    def startSSLFlows(self):
        self.wanemsession.execute("killall openssl")
        self.tgsession.execute("killall openssl")
        time.sleep(30)
        self.step.genInfo("openssl s_server -cert %s -key %s -accept 443 -msg" % (self.crt_file, self.key_file))
        self.tgsession.execute("openssl s_server -cert %s -key %s -accept 443 -msg" % (self.crt_file, self.key_file))
        time.sleep(1)
        self.step.genInfo('openssl s_client -connect %s:443 -CAfile %s/%s &' % (self.tg_ip, self.ssl_dir,self.crt_file))
        self.wanemsession.execute('openssl s_client -connect %s:443 -CAfile %s/%s &' % (self.tg_ip, self.ssl_dir,self.crt_file), timeout=20)
        time.sleep(2)

        self.verifySSLFlow()

    def verifySSLFlow(self):
        self.application_name = "https"
        self.verifySSLFlowDetail()

    def verifySSLFlowDetail(self):
        self.step.genStep("Get matched https flows.")
        assert_true(
            self.flowscli.verifyFlowsCount(self.spsessions[2], 1, ports=['443'], src_ip=self.wanem_ip, dst_ip=self.tg_ip))
        src_ip = self.wanem_ip
        dst_ip = self.tg_ip
        port = '443'
        loop_times = 0
        for loop_times in range(6):
            details = self.getFlowDetailRestByIPs(val="443", ips=[self.wanem_ip.lower(), self.tg_ip.lower()], other_app='yes')
            self.step.genInfo("Flow details: %s" % details)
            if len(details) > 0:
                if 'NAT' in list(details.keys()):
                    if 'NAT' in details['NAT']:
                        assert_equal(details['NAT']['NAT']['NAT type'], "fw-passthru")
                        assert_equal(details['NAT']['NAT']['NAT Port'], str(port))
                        assert_equal(details['NAT']['NAT']['NAT flow state'], "Forward NAT")
                        if 'Original IP' in list(details['NAT']['NAT'].keys()):
                            assert_true(details['NAT']['NAT']['Original IP'] == src_ip)
                        if 'NAT IP' in list(details['NAT']['NAT'].keys()):
                            assert_true(details['NAT']['NAT']['NAT IP'] == dst_ip)
                    elif 'WAN DNAT' in details['NAT']:
                        assert_equal(details['NAT']['WAN DNAT']['NAT type'], "fw-passthru")
                        assert_equal(details['NAT']['WAN DNAT']['NAT Port'], str(port))
                elif 'NAT Info' in list(details.keys()):
                    assert_equal(details['NAT Info']['NAT']['NAT type'], "fw-passthru")
                    assert_equal(details['NAT Info']['NAT']['NAT Port'], str(port))
                    assert_equal(details['NAT Info']['NAT']['NAT flow state'], "Forward NAT")
                    if 'Original IP' in list(details['NAT Info']['NAT'].keys()):
                        assert_true(details['NAT Info']['NAT']['Original IP'] == src_ip)
                    if 'NAT IP' in list(details['NAT Info']['NAT'].keys()):
                        assert_true(details['NAT Info']['NAT']['NAT IP'] == dst_ip)
                elif 'NAT Info (Passthrough)' in list(details.keys()):
                    assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT type'], "fw-passthru")
                    assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT Port'], str(port))
                    assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT flow state'], "Forward NAT")
                    assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['Original IP'], src_ip)
                break
            else:
                time.sleep(2)
        assert_true(loop_times < 5)

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        self.before()

        self.configure_security_mode(sps_num=self.sps_num)
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration)
        time.sleep(20)
        self.prepareCertificate()
        time.sleep(30)
        self.startSSLFlows()

        self.after()

    def tearDown_Case(self):
        self.wanemsession.execute("killall openssl")
        self.tgsession.execute("killall openssl")

    def test_portforwarding_dmz_ilrm_stateful_https_src_ip_dest_ip(self):
        self.systemInboundPortForwardingDMZTemp()
