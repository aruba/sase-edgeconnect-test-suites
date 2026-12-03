from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemIDSTemp(SystemVxoaVRFTemp, FlowsHelpers, object):
    """
    This is a template for IDS testcases.

    author: srath
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.sp3 = self.sps[2]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.url1 = "https://" + self.flow_dst_ip2
        self.HA_apps = self.drive_data['HA_appliances']
        self.ports = self.drive_data['ports']
        self.tgs_name = [self.traffic_src1, self.traffic_src2]
        self.ids_sps_name = self.drive_data['IDS_appliances']
        self.ids_tap_int = self.drive_data['IDS_tap_int']
        self.ids_zone = self.drive_data['IDS_zone']
        self.ids_vrf = self.drive_data['IDS_vrf']
        self.patterns = self.drive_data['patterns']
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.src_ip=None
        self.dst_ip=None
        self.wanem_session = session.Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[0])
        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def get_dst_ip_from_https_log(self, url):
        self.step.genStep("Get https server IP from previous https log " + self.curl_output_file)
        http_src_sess = self.traffic_src_sess
        output = http_src_sess.execute('cat %s' % self.curl_output_file)
        #* Connected to www.facebook.com (<redacted-ip>) port 443 (#0) ...
        ip = re.search("Connected to .*%s \((.*)\) "%url,output).group(1)
        return ip

    def enable_ids(self, enable=True, sps=[]):
        self.step.genStep("Enabling IDS on appliances %s" % str(sps))
        if not sps:
            sps = self.ids_sps_name
        app_ids = []
        for sp in sps:
            app_ids.append(self.getApplianceID(sp))
        if enable:
            body = {"enabled": app_ids, "disabled": []}
        else:
            body = {"enabled": [], "disabled": app_ids}
        putGmsRestSession(GmsRestURL.IDS_STATE, body)
        time.sleep(60) # waiting for config to get pushed
        self.step.genInfo("IDS enabled")

    def add_suricata_license(self, sps=[]):
        if not sps:
            sps = self.ids_sps_name
        for sp in sps:
            self.step.genStep("Adding suricata license to appliance %s" % sp)
            spsession = self.spsession[sp]
            output = spsession.execute("show version")
            lines = output.splitlines()
            for line in lines:
                if "App Git Hash:" in line:
                    githash = line.split("App Git Hash:")[1].strip()
                    break
            entry = "lic_ultd_" + githash
            cmd = "echo " + entry + " > /etc/suricata/suricata_runtime_config.txt"
            cmd2 = "echo enable_ids_on_unsupported_models >> /etc/suricata/suricata_runtime_config.txt"
            applianceCliToShell(spsession)
            resp = spsession.execute(cmd)
            resp = spsession.execute(cmd2)
            applianceShellToCli(spsession)
            self.step.genInfo("Suricata License added")

    def check_suricata_log(self, sp=None, expected_pattern=None, pattern_present=True, lines=0):
        if sp is None:
            sp = self.sp1['name']
        self.step.genStep("Verifying %s in suricata logs in the appliance %s" % (expected_pattern, sp))
        if lines == 0:
            cmd = "cat /var/log/suricata/suricata.log"
        else:
            cmd = "tail -" + lines + " /var/log/suricata/suricata.log"
        spsession = self.spsession[sp]
        applianceCliToShell(spsession)
        resp = spsession.execute(cmd)
        applianceShellToCli(spsession)
        if pattern_present:
            assert expected_pattern in resp
        else:
            assert_false(expected_pattern in resp)

        self.step.genInfo("Verified pattern in suricata")

    def check_suricata_log_lines(self, sp=None, expected_pattern=None):
        if sp is None:
            sp = self.sp1['name']
        self.step.genStep("Verifying number of lines with pattern %s in suricata logs in the appliance %s" % (expected_pattern, sp))
        cmd = "grep '" + expected_pattern + "' /var/log/suricata/suricata.log | wc -l"
        spsession = self.spsession[sp]
        applianceCliToShell(spsession)
        response = spsession.execute(cmd)
        applianceShellToCli(spsession)
        self.step.genInfo("%s number of lines present with pattern %s" % (response, expected_pattern))
        return response

    def scan_ip(self,tgsess=None, ip=None):
        self.step.genStep("Scanning the IP %s with namp" %ip )
        if tgsess is None:
            tgsess = self.tgs[0]['tgsess']
        cmd = "nmap " + ip
        resp = tgsess.execute(cmd)
        self.step.genInfo(str(resp))
        time.sleep(15)

    def check_suricata_stats(self, sp=None, statfile=None, expected_pattern=None, pattern_present=True, lines=0):
        if statfile is None:
            self.step.genStep("Verifying %s in latest suricata stats file in the appliance %s" % (expected_pattern, sp))
        else:
            self.step.genStep("Verifying %s in suricata stats file %s in the appliance %s" % (expected_pattern, statfile, sp))
        if sp is None:
            sp = self.sp1['name']
        if statfile is None:
            if lines == 0:
                cmd = "cat /var/log/suricata/stats/`ls -Art /var/log/suricata/stats/ | tail -1`"
            else:
                cmd = "tail -" + lines + " /var/log/suricata/stats/`ls -Art /var/log/suricata/stats/ | tail -1`"
        else:
            if lines == 0:
                cmd = "cat /var/log/suricata/stats/" + statfile
            else:
                cmd = "tail -" + lines + " /var/log/suricata/stats/" + statfile

        spsession = self.spsession[sp]
        applianceCliToShell(spsession)
        resp = spsession.execute(cmd)
        applianceShellToCli(spsession)
        if pattern_present:
            assert expected_pattern in resp
        else:
            assert_false(expected_pattern in resp)
        self.step.genInfo("Verified pattern in suricata stats file")

    def delete_suricata_stats(self, sp=None, statfile=None):
        self.step.genStep("Deleting all suricata stats files in the appliance %s" % sp)
        if sp is None:
            sp = self.sp1['name']
        cmd = "rm /var/log/suricata/stats/*.log"
        spsession = self.spsession[sp]
        applianceCliToShell(spsession)
        resp = spsession.execute(cmd)
        applianceShellToCli(spsession)
        self.step.genInfo("Deleted all suricata stats files")

    def get_IDS_rules(self):
        self.step.genStep("Fetching all IDS rules")
        data = getGmsRestSession(GmsRestURL.IDS_ALL_RULES)
        self.step.genInfo("Fetched all IDS rules")
        return data
