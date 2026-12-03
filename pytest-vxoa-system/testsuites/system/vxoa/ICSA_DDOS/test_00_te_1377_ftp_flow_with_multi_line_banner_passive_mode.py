import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_00_te_1377_ftp_flow_with_multi_line_banner_passive_mode
]
class Test_00_Te_1377_Ftp_Flow_With_Multi_Line_Banner_Passive_Mode(SystemVxoaTemp,TestCase):
    """
    FTP Data Channel Flow not correctly identified by DPI when multi line banner is used by FTP server, Passive mode
    uses random port from 1024 and 65535.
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

    def test_00_te_1377_ftp_flow_with_multi_line_banner_passive_mode(self):
        self.dst_tg_sess.execute("sed -i 's/anonymous_enable=NO/anonymous_enable=YES/g' /etc/vsftpd/vsftpd.conf")
        self.dst_tg_sess.execute(
            "sed -i 's/#connect_from_port_20=YES/connect_from_port_20=YES/g' /etc/vsftpd/vsftpd.conf")
        # self.dst_tg_sess.execute("sed -i '/ftpd_banner=Welcome to blah FTP service./c\banner_file=/etc/vsftpd.banner' /etc/vsftpd/vsftpd.conf")
        self.dst_tg_sess.execute("systemctl restart vsftpd")
        self.step.genInfo("Test to Verifying FTP flows on port 21 / random port")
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
        self.src_tg_sess.sendline("get messages")
        time.sleep(3)
        self.src_tg_sess.PROMPT = '\\[PEXPECT\\][\\$\\#] '
        self.src_tg_sess.sendline("bye")
        time.sleep(3)
        self.src_tg_sess.prompt()
        output = self.src_tg_sess.execute("ls -ltr | grep messages")
        self.step.genInfo("file ftped : %s" % output)
        self.step.genInfo("verify flows for port 21 and random data port")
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
        self.flow_count = 2
        self.flow_index = 1
        assert_true(
            self._verifyFlowDetail(
                netpk=self.netpk1,
                dst=self.src_tg_eth1_ip,protocol="ftp",
                src=self.dst_tg_eth1_ip, uptime="term5m",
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

    def _verifyFlowDetail(
            self,
            netpk=None,
            src=None,
            dst=None,
            protocol=None,
            multiple_details=False,
            expected_flow_details=None,
            uptime=None,
            section='General',
            sub_section=None,
            flow_field=None,
            value=None):
        """
                Verify flow detail for specific flows
                if multiple_details is True, user has to provide details in following format (example)
                expected_flow_details = [
                                        {'section' : 'General',
                                         'sub_section' : 'Segments',
                                         'flow_field' : 'Source Segment',
                                         'value' : 'red'
                                        },
                                        {'section' : 'NAT',
                                         'sub_section' : 'LAN SNAT',
                                         'flow_field' : 'NAT IP',
                                         'value' : '<redacted-ip>'
                                        }]
        """
        self.step.genStep("Fetching Flow with src and dst ip")
        if uptime is None:
            uptime = "last5m"
        if src and dst:
            self.url = "flow?nePk=" + netpk + "&&ip1=" + src + "&&&ip2=" + dst + "&&&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol=" + \
                protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        self.step.genStep(self.url)
        self.af1 = getGmsRestSession(self.url)
        self.step.genInfo(self.af1)
        fl_lst = [x for x in self.af1["flows"] if src and dst in x]
        self.step.genInfo(fl_lst)
        if len(fl_lst) >= 1:
            for i in fl_lst:
                if i[17] != 21:
                    id = i[0]
                    seq = i[1]
                    break
            self.getflowurl = "flow/flowDetails2?nePk=" + netpk + \
                "&id=" + str(id) + "&seq=" + str(seq)
            flow_detail_list = getGmsRestSession(self.getflowurl)
            self.step.genInfo(flow_detail_list)
            flow_detail = {}
            for i in flow_detail_list:
                flow_detail.update(i)
            self.step.genInfo(
                "expected_flow_details %s " %
                expected_flow_details)
            if multiple_details:
                assert expected_flow_details is not None, "A list of flow details(dictionary) expected"
                for details in expected_flow_details:
                    self.found = False
                    try:
                        act_details = flow_detail[details['section']]
                        act1_details = act_details[details['sub_section']]
                        for i in act1_details:
                            if str(
                                details['value']) in str(
                                i.get(
                                    details['flow_field'])):
                                self.step.genInfo(
                                    "Required flow Detail for specific flow found")
                                self.step.genInfo(
                                    "Actual Value-> %s : Expected-> %s" %
                                    (i.get(
                                        details['flow_field']),
                                        details['value']))
                                self.found = True
                                break
                        if not(self.found):
                            self.step.genInfo(
                                "Following flow Detail for specific flow not found")
                            self.step.genInfo(str(details))
                            #self.step.genInfo("The found value is %s" % str(act_details[details['sub_section']][details['flow_field']]))
                            return False
                    except KeyError as e:
                        self.step.genInfo(
                            "Following flow Detail for specific flow not found")
                        self.step.genInfo(str(details))
                        self.step.genInfo(e)
                        return False
                return True
            else:
                assert sub_section is not None, "Please provide valid sub_section"
                assert flow_field is not None, "Please provide valid flow_field"
                assert value is not None, "Please provide valid value to be verified"
                act_details = flow_detail[section]
                if act_details[sub_section][flow_field] == value:
                    self.step.genInfo(
                        "Required flow Detail for specific flow found")
                    return True
                else:
                    self.step.genInfo(
                        "Required flow Detail for specific flow not found")
                    return False
        else:
            self.step.genInfo("Flow not found")
            return False