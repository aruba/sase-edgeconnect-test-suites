import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import DhcpHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.bgp_phase1_mini,
    pytest.mark.TestVerifyBGPWorkWithDHCPEnable
]
class TestVerifyBGPWorkWithDHCPEnable(DhcpHelpers, TestCase):
    """
    vxoa-24531: enable_and_verify_bgp_work_with_dhcp_enable

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR1-DC']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Wanem-Internet
        self.wanemsession = createWanemCliSession(0)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.dc_wan1 = self.tb_params['dc-ecv-wan1-ip']
        self.dc_lan1 = self.tb_params['dc-ecv-lan1-ip']
        self.vr1_g2 = self.tb_params['VR1-G2']
        self.vr2_g2 = self.tb_params['VR2-G2']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr4_g1 = self.tb_params['VR4-G1']
        self.wm_eth1 = self.tb_params['wanem-internet-eth1']
        self.vr1_g1 = self.tb_params['VR1-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 100
        self.bgp_router_ip = self.dc_wan1
        self.bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config = [
            [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]
        ]
        # PE-router on wan0
        self.vr1_ip = self.vr1_g2
        self.vr1_asn = 101
        self.vr1_import = 'enable'
        self.vr1_metric = 0
        self.vr1_type = 'PE-router'
        self.vr1_export = int('d', 16)
        self.vr1_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr1_ip, self.vr1_asn, self.vr1_import, self.vr1_metric, self.vr1_type, self.vr1_export, self.vr1_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [
            [self.vr1_asn, self.dc_wan0, self.bgp_asn, self.vr1_pwd, self.vr_bgp_redistribute]
        ]
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True


    def test_VerifyBGPWorkWithDHCPEnable(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)

        self.step.genStep('Configure DHCP server and enable dhcp client on wan0')
        dhcpWanem = self.getDhcpConfigurationFromIp(ip=self.wm_eth1, startIp=10, endIp=20, ntp=(lab_credentials.get('ip_2920')), router=self.vr1_g1)
        dhcpDCECV = self.getDhcpConfigurationFromIp(ip=self.dc_wan0, startIp=10, endIp=20, ntp=(lab_credentials.get('ip_2920')), router=self.vr1_g2)
        self.step.genStep("Setup DHCP server on wanem and start dhcpd service.")
        dhcpd_content = (
            "ddns-update-style interim;\n"
            "ignore client-updates;\n"
            "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
            "}\n"
            "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
            "}\n"
            % ( dhcpWanem['dhcp_subnet'],
                dhcpWanem['dhcp_netmask'],
                dhcpWanem['dhcp_range_from'],
                dhcpWanem['dhcp_range_to'],
                dhcpWanem['dhcp_subnet_mask'],
                dhcpWanem['dhcp_boardcast'],
                dhcpWanem['dhcp_router'],
                dhcpWanem['dhcp_dns'],
                dhcpWanem['dhcp_ntp'],
                dhcpWanem['dhcp_default_lease_time'],
                dhcpWanem['dhcp_max_lease_time'],

                dhcpDCECV['dhcp_subnet'],
                dhcpDCECV['dhcp_netmask'],
                dhcpDCECV['dhcp_range_from'],
                dhcpDCECV['dhcp_range_to'],
                dhcpDCECV['dhcp_subnet_mask'],
                dhcpDCECV['dhcp_boardcast'],
                dhcpDCECV['dhcp_router'],
                dhcpDCECV['dhcp_dns'],
                dhcpDCECV['dhcp_ntp'],
                dhcpDCECV['dhcp_default_lease_time'],
                dhcpDCECV['dhcp_max_lease_time'])
        )

        self.wanemsession.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        self.wanemsession.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % dhcpd_content)
        self.wanemsession.execute("service dhcpd restart")

        self.step.genStep("Config DHCP/Relay on VR1")
        self.vrs[0]['vr_sess'].execute("", timeout=120)
        self.vrs[0]['vr_sess'].execute("conf t")
        self.vrs[0]['vr_sess'].execute("service dhcp")
        self.vrs[0]['vr_sess'].execute("ip dhcp relay information option")
        self.vrs[0]['vr_sess'].execute("interface GigabitEthernet1")
        self.vrs[0]['vr_sess'].execute("ip helper-address %s" % self.wm_eth1)
        self.vrs[0]['vr_sess'].execute("exit")
        self.vrs[0]['vr_sess'].execute("interface GigabitEthernet2")
        self.vrs[0]['vr_sess'].execute("ip helper-address %s" % self.wm_eth1)
        self.vrs[0]['vr_sess'].execute("end")
        time.sleep(15)

        self.step.genStep("Enable DHCP on wan0")
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')

        self.step.genStep("Sleep 60 seconds to get dhcp ip address for wan0")
        time.sleep(60)

        self.step.genStep("Verify wan0 could receive an IP via DHCP in 2 minutes")
        response = ''
        for num in range(1,25):
            self.step.genStep("Loop: %d/25" % num)
            response = self.spsessions[0].execute("show interfaces wan0")
            if 'IPv4 address' in response:
                break
            else:
                time.sleep(5)
        self.dc_wan0 = re.findall("IPv4 address.*?([0-9.]+)", response)[0]
        self.step.genInfo("Get dhcp assigned ip address for wan0: " + self.dc_wan0)

        self.__rebootAppliance(0)

        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

        self.step.genStep("Configure BGP on DC-ECV")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

        for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

    def __rebootAppliance(self, sp=0):
        for num in range(1, 21):
            self.step.genStep("Retry the %d/20 times to reboot appliance in every 30 seconds" % num)
            self.spsessions[sp].execute('wr m', timeout=60)
            try:
                ret = self.spsessions[sp].execute('reboot', timeout=60)
                if 'Request failed' not in ret:
                    self.step.genWarning("System shutdown initiated -- logging off.")
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    break
                else:
                    time.sleep(30)
            except Exception as e:
                self.step.genWarning("System shutdown initiated -- logging off. This will take a few minutes...reboot")
                break
        session.waitForAppliancesToReboot([self.spsessions[sp]], final_wait=120)
        self.step.genStep("Regain appliance session")
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Stop service dhcpd on wanem.")
            self.wanemsession.execute("service dhcpd stop")
            self.wanemsession.execute("mv -f /etc/dhcp/dhcpd.conf.bak /etc/dhcp/dhcpd.conf")

            self.step.genStep('Close wanem.')
            closeWanemCliSession(self.wanemsession)

            self.step.genStep("Restore wan0 configuration and reboot appliance.")
            self.restoreInterfaces([self.spsessions[0]], [self.sps[0]])
            self.__rebootAppliance(0)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)