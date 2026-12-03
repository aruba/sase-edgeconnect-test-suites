from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_ids_ips_temp import SystemVxoaIDSIPSTemp

class SystemVxoaIDSIPSSignatureFamilyTemp(SystemVxoaIDSIPSTemp):
    """
    This is a template for IDS/IPS signature family testcases.
    author: Daneswari Devarapu
    """
    def init(self):
        self.suricata_4x_sps_name = ["autovrf2-ecvd"]
        self.suricata_4x_tg = "autovrf2-tgd1"
        self.suricata_6x_sps_name = [i for i in self.ids_sps_name if i != "autovrf2-ecvd"]
        self.suricata_4x_build = self.drive_data["suricata_4x_version_build"][0]
        self.skip_error_check = False
        self.init_test()
        #This should be runing to check any error msgs displayed due to the test case configuration
        self.error_counts_before_test = self.check_tunneld_errors_suricata_log_lines()

    def create_signature_profile_with_signature_family(self, profile="custom1", signature_family="5.x", oldName=''):
        """
        Create a new custom profile with signature family.
        """
        if oldName:
            self.step.genStep("Rename profile %s to %s" % (oldName, profile))
        else:
            self.step.genStep("Create a new signature profile named %s" % profile)
        profile_data = getGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES)
        if oldName:     # If oldName is passed with some value, then renaming
            for i in range(len(profile_data)):
                if profile_data[i]['name'] == oldName:
                    del profile_data[i]
                    break
        else:           # crating new profile
            # check if profile already exists, if yes, then delete it, before creating profile with same name
            for i in range(len(profile_data)):
                if profile_data[i]['name'] == profile:
                    del profile_data[i]
                    break
        profile_data.append({'name': profile, 'oldName': oldName, 'config': {}, "signature_family": signature_family})
        postGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES, profile_data)
        self.step.genInfo("Waiting for 90 seconds for IDS/IPS settings to get pushed to all appliances")
        time.sleep(90)

    def check_tunneld_errors_suricata_log_lines(self):
        tunneld_error_cmd = "grep tunneld.ERR /var/log/messages | wc -l"
        suricata_errors_cmd = "grep ERRCODE: /var/log/suricata/suricata.log | wc -l"
        res = []
        for spsession in self.spsessions:
            #spsession = self.spsession[sp]
            applianceCliToShell(spsession)
            self.step.genStep("Verifying number of lines with tunneld.ERR pattern in var log messages")
            spsession.execute("grep tunneld.ERR /var/log/messages")
            tunneld_errors_count = spsession.execute(tunneld_error_cmd)
            self.step.genStep("Verifying number of lines with pattern ERRCODE: in suricata logs")
            spsession.execute("grep ERRCODE: /var/log/suricata/suricata.log")
            suricata_errors_count = spsession.execute(suricata_errors_cmd)
            applianceShellToCli(spsession)
            self.step.genInfo("%s number of lines present with pattern tunneld.ERR" % tunneld_errors_count)
            self.step.genInfo("%s number of lines present with pattern ERRCODE:" % suricata_errors_count)
            res.append((suricata_errors_count, tunneld_errors_count))
        return res

    def tearDown(self):
        ##This should be runing to checkk any error msgs displayed due to the test case configuration
        self.error_counts_after_test = self.check_tunneld_errors_suricata_log_lines()
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.clear_config()
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        self.step.genInfo(f"Error count for all appliances: \nbefore tests: {self.error_counts_before_test}\n after tests: {self.error_counts_after_test}")
        if not self.skip_error_check:
            assert_true(self.error_counts_after_test == self.error_counts_before_test,
                    "Error messages found during test execution. check suricata errors or tunneld errors")

