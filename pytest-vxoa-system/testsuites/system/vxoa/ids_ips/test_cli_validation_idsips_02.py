import lab_credentials
import pytest
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_cli_validation_idps_02
]
class TestCliValidationIDPS02(SystemVxoaIDSIPSTemp, TestCase):
    """
    Executes a command to show detailed IDPS stats, defines required fields, checks their presence,shows brief IDPS stats before and after clearing, and checks required fields' presence.
    VXOA-XXXXX 
    author: Daneswari
    Steps:
    Executes a command to show detailed IDPS stats and stores the result in idpsstats_detail.
    Defines a list of required fields that must be present in the IDPS stats.
    Checks if each required field is present in the detailed IDPS stats.
    Executes a command to show brief IDPS stats before clearing and stores the result in idpsstats_brief_before_clear.
    Checks if each required field is present in the brief IDPS stats before clearing.
    Executes a command to clear the IDPS stats.
    Executes a command to show brief IDPS stats after clearing and stores the result in idpsstats_brief_after_clear.
    Checks if each required field is present in the brief IDPS stats after clearing.
    """

    def init(self):
        app_nepk = str(self.getApplianceID(self.sp1['name']))
        app_version = getGmsRestSession(GmsRestURL.APPLIANCE_SW_VERSION % (app_nepk, False))
        active_partition = list(filter(lambda x: (x["active"]), app_version))
        current_version = active_partition[0]["build_version"]
        beyond_supported_version = compareVersion(current_version, (lab_credentials.get('ip_0436')))  #### <redacted-ip>+ @VXOA-80439
        assert_true(beyond_supported_version, "IDS IPS commands are supported from 9.4.4+")

    def test_cli_validation_idps_02(self):
        idpsstats_detail = self.spsessions[0].execute('show idps stats detail')

        required_fields = ["Total IDS Packet counter sent to IDPS Engine",
                           "Total IPS-P Packet counter sent to IDPS Engine",
                           "Total IPS-I Packet counter sent to IDPS Engine",
                           "Total IPS-I Packet counter received from IDPS Engine"]

        [assert_true(field in idpsstats_detail, "Field >>>>>%s<<<< not found in the idps status" % field) for field in required_fields]


        self.apply_ids_ips(mode='ips_lookaside')
        self.apply_signature_profile_to_appliance(profile="Default")

        idpsstats_brief_before_clear = self.spsessions[0].execute('show idps stats brief')
        [assert_true(field in idpsstats_brief_before_clear, "Field >>>>>%s<<<< not found in the idps status" % field) for field in required_fields]

        self.spsessions[0].execute('clear idps stats')

        idpsstats_brief_after_clear = self.spsessions[0].execute('show idps stats brief')

        [assert_true(field in idpsstats_brief_after_clear, "Field >>>>>%s<<<< not found in the idps status" % field) for field in required_fields]

        before_clear_counters = [re.search(f"{i}:\s+(\d+)", idpsstats_brief_before_clear).group(1) for i in required_fields]
        after_clear_counters = [re.search(f"{i}:\s+(\d+)", idpsstats_brief_after_clear).group(1) for i in required_fields]

        result = [int(i) > int(j) or int(j)==0 for i,j in zip(before_clear_counters,after_clear_counters)]
        self.step.genInfo(f"Stats to compare:\nBefore clear{before_clear_counters}\n After clear {after_clear_counters}")
        assert_true(all(result), "Clear idps stats is not working as expected")

        idpserror_stats = self.spsessions[0].execute('show idps error stats')

        assert_true(idpserror_stats=="", "Error stats are not empty")
