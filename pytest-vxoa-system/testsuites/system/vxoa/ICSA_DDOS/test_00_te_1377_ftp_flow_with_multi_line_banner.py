import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_00_te_1377_ftp_flow_with_multi_line_banner
]
class Test_00_Te_1377_Ftp_Flow_With_Multi_Line_Banner(SystemVxoaTemp,TestCase):
    """
    FTP Data Channel Flow not correctly identified by DPI when multi line banner is used by FTP server with passive off.
    Description:FTP flow as identified as TCP with multi line banner
    Supported Version: <redacted-ip>+
    Config: VSFTP running one server and ftp client on another machine.
    author: jkumar
    Feature: FTP flow classification.
    steps:
    1.Enable FTP server on TGA by installing vsftpd
    2.In the /etc/vsftpd/vsftpd.conf  comment out the default banner knob “ftpd_banner=“ and un-comment “anonymous_enable=YES”
    3.Create a new multi line text file under /etc/ and name it as 'vsftpd.banner'
    4.Add a new config knob 'banner_file=/etc/vsftpd.banner' in /etc/vsftpd/vsftpd.conf
    5.Create a new data file say 'messages; which has some arbitrary data in it,  place it under “/var/ftp/pub" and give it read access
    6.Restart the vsftpd service using systemctl restart vsftpd
    7.From TGB ftp into TGA, use the data path interfaces connected to ECV-A and ECV-D (not the managment interfaces)
    8.Use anonymous login and turn off passive mode from the ftp prompt
    9.download the data file 'messages and check the flows for DUT in Orchestrator for tcp ports 20 amd 21
    10.verify flow it should be FTP on port 20 and 21.
    """
    def init(self):
        self.nepks = self.getAllApplianceID()
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'], params_match_rule='full')
        self.tg_ses = []
        for tg in self.tgs_info:
            self.tg_ses.append(tg['tgsess'])
        self.tg_ses[0].execute("systemctl stop firewalld")
        self.tg_ses[1].execute("systemctl stop firewalld")
        self.src_tg_sess = self.tg_ses[1]
        self.dst_tg_sess = self.tg_ses[0]
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp_names = [x['name'] for x in self.sps]
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.tgs_name = self.drive_data['tgs']
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        logger.info(self.appliances)
        self.gmsrest = GmsRest()
        self.netpk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'].upper())
        self.netpk2 = self.gmsrest.getAppliancesNepk(self.sps[1]['name'].upper())
        ################################
        self.dst_tg_eth1_ip = self.testbed_params['TG1_DPIP']
        self.src_tg_eth1_ip = self.testbed_params['TG2_DPIP']
        ##################################

        self.biodetail = {'name': 'Catchall', 'wanPorts': {"primary": [1], "backup": []}, 'boostTraffic': True,
                          'zoneId': 0, 'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["local_breakout"],
                                             "localBreakout": {"primary": ["2"], "backup": []}}, 'match': {
                "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.step.genStep('GMS remove Apply Overlay')
        self.gmsrest.removeApplyOverlay()
        self.step.genStep('GMS remove Overlay')
        self.gmsrest.delOverlays()
        self.createBIO(BIOdetail=self.biodetail)
        self.applyBIO(BIO="Catchall")
        self.flow_count=1
        self.flow_index = 0

    def test_00_te_1377_ftp_flow_with_multi_line_banner(self):
        self.dst_tg_sess.execute("sed -i 's/anonymous_enable=NO/anonymous_enable=YES/g' /etc/vsftpd/vsftpd.conf")
        self.dst_tg_sess.execute(
            "sed -i 's/#connect_from_port_20=YES/connect_from_port_20=YES/g' /etc/vsftpd/vsftpd.conf")
        # self.dst_tg_sess.execute("sed -i '/ftpd_banner=Welcome to blah FTP service./c\banner_file=/etc/vsftpd.banner' /etc/vsftpd/vsftpd.conf")
        self.dst_tg_sess.execute("systemctl restart vsftpd")
        self.step.genInfo("Test to Verifying FTP flows on port 21 / 20")
        self.src_tg_sess.execute("killall ftp")
        self.clear_buffer(self.src_tg_sess)
        self.step.genStep("Start FTP")
        self.src_tg_sess.PROMPT = "Name ({}:root): ".format(self.dst_tg_eth1_ip)
        self.src_tg_sess.sendline("ftp %s" % self.dst_tg_eth1_ip)
        time.sleep(3)
        self.src_tg_sess.prompt()
        self.step.genInfo("Multiline banner is :%s" % self.src_tg_sess.buffer)
        assert_true("welcome to sliverpeak" in self.src_tg_sess.buffer and "testing the DPI inspection of" in
                    self.src_tg_sess.buffer and "FTP packets" in self.src_tg_sess.buffer, "mutiline banner present")
        self.src_tg_sess.PROMPT = "Password: "
        self.src_tg_sess.sendline("anonymous")  # % self.dst_tg_eth1_ip)
        time.sleep(3)
        self.src_tg_sess.prompt()
        self.src_tg_sess.PROMPT = "ftp> "
        self.src_tg_sess.sendline("anonymous")
        self.src_tg_sess.prompt()
        time.sleep(3)
        self.src_tg_sess.PROMPT = "ftp> "
        self.src_tg_sess.sendline("cd pub")
        time.sleep(3)
        self.src_tg_sess.prompt()
        self.src_tg_sess.PROMPT = "ftp> "
        self.src_tg_sess.sendline("passive")
        time.sleep(3)
        self.src_tg_sess.prompt()
        self.src_tg_sess.sendline("get messages")
        time.sleep(3)
        self.src_tg_sess.PROMPT = '\\[PEXPECT\\][\\$\\#] '
        self.src_tg_sess.sendline("bye")
        time.sleep(3)
        self.src_tg_sess.prompt()
        output = self.src_tg_sess.execute("ls -ltr | grep messages")
        self.step.genInfo("file ftped : %s" % output)
        self.step.genInfo("verify flows for port 21 and 20")
        expected_flow_details = [{'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Application',
                                  'value': "Ftp (port-protocol)"},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Application Group',
                                  'value': "File_Sharing"}]
        assert_true(
            self.verifyFlowDetail(
                sp=self.sps[0],
                src_ip=self.src_tg_eth1_ip,
                dst_ip=self.dst_tg_eth1_ip,
                port=21,ended_flow=True,
                multiple_details=True,
                expected_flow_details=expected_flow_details,))
        expected_flow_details = [{'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Application',
                                  'value': "Ftp (state-based)"},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Application Group',
                                  'value': "File_Sharing"}]
        assert_true(
            self.verifyFlowDetail(
                sp=self.sps[0],
                dst_ip=self.src_tg_eth1_ip,
                src_ip=self.dst_tg_eth1_ip,
                port=20, ended_flow=True,
                multiple_details=True,
                expected_flow_details=expected_flow_details, ))


    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        try:
            self.src_tg_sess.PROMPT = '\\[PEXPECT\\][\\$\\#] '
            # self.removeBIO()
            self.src_tg_sess.execute("killall ftp")
            self.src_tg_sess.execute("rm -rf messages")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
             self.dst_tg_sess.execute("sed -i 's/anonymous_enable=YES/anonymous_enable=NO/g' /etc/vsftpd/vsftpd.conf")
             self.dst_tg_sess.execute(
                 "sed -i 's/connect_from_port_20=YES/#connect_from_port_20=YES/g' /etc/vsftpd/vsftpd.conf")
             #self.dst_tg_sess.execute("sed -i '\banner_file=/etc/vsftpd.banner\c/ftpd_banner=Welcome_to_blah_FTP_service.' #/etc/vsftpd/vsftpd.conf")
             self.dst_tg_sess.execute("systemctl restart vsftpd")
             self.src_tg_sess.close()

    def clear_buffer(self, *child):
            for s in child:
                try:
                    s.sendline(' ')
                    time.sleep(4)
                    s.sendline('')
                    time.sleep(4)
                    s.read_nonblocking(1000000, 2)
                except pexpect.TIMEOUT:
                    pass
                finally:
                    s.prompt(1)