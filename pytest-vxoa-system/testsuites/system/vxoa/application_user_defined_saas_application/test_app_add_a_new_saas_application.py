import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_add_a_new_saas_application
]
class TestAppAddaNewSaasApplication(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verification of addition of new SaaS application under Application Definitions in Orchestrator and synchronization to Appliances
    author: wwei
    """


    def test_AppAddaNewSaasApplication(self):
        self.step.genStep("Configure nat on spb")
        natMapData={"data":{"map1":{"prio":{"10":{"comment":"","set":{"0":{"nat_type":"source-nat","nat_dir":"inbound","nat_ip":"auto","nat_ip_fallback":False}},"match":{"0":{"src_ip":(lab_credentials.get('ip_2165') + "/32"),"dst_ip":("0.0.0.0/0")}}}}}},
                    "options":{"activeMap":"map1","selectedMap":"map1","merge":False,"templateApply":False}}
        appliancePost('natMaps',natMapData,'yes')

        self.step.genStep("Configure admin distance on spa")
        adminDistanceData={}
        if compareApplianceVersion(self.spsessions[0],'8.3.0'):
            adminDistanceData={"sub_shared":10,"ibgp":20,"local":20,"ospf":20,"sub_shared_bgp":20,"sub_shared_ospf":20,"ebgp":25}
        elif compareApplianceVersion(self.spsessions[0],'8.2.0'):
            adminDistanceData={"sub_shared":10,"sub_shared_bgp":20,"local":20,"bgp_br":20,"bgp_tr":20,"ospf":20,"sub_shared_ospf":20,"bgp_pe":25}
        else:
            adminDistanceData={"sub_shared":10,"ospf":20,"sub_shared_ospf":20,"ibgp":20,"sub_shared_bgp":20,"local":20,"ebgp":25}
        appliancePost("adminDistance",adminDistanceData)

        self.step.genStep("Configure proxy_type on spa and spb")
        optimizationMapsDate={"data":{"map1":{"prio":{"10":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"ssl","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{}}}}}},"options":{"activeMap":"map1","selectedMap":"map1","merge":False,"templateApply":False}}
        appliancePost('optimizationMaps',optimizationMapsDate)
        appliancePost('optimizationMaps',optimizationMapsDate,'yes')

        self.step.genStep("Add a new SaaS Application:")
        self.addUserdefinedSaasApplication()

        self.step.genStep("Verify the newly added userdefine SaaS on GMS")
        userdefine_saas=getGmsRestSession("applicationDefinition/saasClassification?resourceKey=userDefined")
        str=userdefine_saas['25001']['application']
        assert_true(str,'Ecorg')

        self.step.genStep("Synchronize appliance configuration.")
        self.synchronizeApplianceConfiguration()
        time.sleep(300)

        self.step.genStep("Verify that the user defined SaaS app is reflected in the appliances when the enable SaaS optimization is checked in.")
        self.enableApplianceSaasOptimization()

        spa_saas_data=applianceGet("cloudApplications/config")
        str2=spa_saas_data['application']['25001']['app_name']
        assert_true(str2, 'Ecorg')





