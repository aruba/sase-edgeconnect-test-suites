import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_saas_uda_temp import *

pytestmark = [
    pytest.mark.systemtest_saas_user_define_application,
    pytest.mark.test_tc10_saas_app_optimize_advertise_route_TE807
]
class TestSaasAppOptimizeAdvertiseTE807(SystemVxoaSaasUdaTemp, TestCase):
    """
    Jira ID: VXOA-61444
    CFD: TE807, VXOA-58161: SaaS routes not enabled as expected
    Advertise routes for Adobe application and check saas monitor, verify routes with nexthop and interface.
    author: Daneswari
    """
    def initial_config(self):
        self.step.genStep('Set rtt interval as 60min')
        allCloudRes = {'rtt_interval' : 3600}
        res = appliancePostBySp(RestURL.CLOUD_APPLICATIONS_CONFIG, allCloudRes, self.sp2)
        self.step.genInfo(str(res))
        self.step.genStep('Set "Do Not Decrypt SSL Traffic"')
        self.data ={"config": {"signing": {}, "cert-substitution": False, "builtin_signing": True}}
        appliancePostBySp(RestURL.SSLSUBSTITUTECERT, self.data, self.sp2)
        self.application_name = "Adobe"

    def test_tc10_saas_app_optimize_advertise_route_TE807(self):
        self.initial_config()
        self.step.genStep('Advertise routes for application name:' + self.application_name)
        self.changeSaasOptimizeAdvertiseOnAppliance(sps=[self.sp2], client_enabled=True, advertise_value=True,
                                                    rtt_threshold=2000,
                                                    appName=self.application_name)
        self.step.genStep('Wait for some time and Monitor saas optimization')
        time.sleep(180)
        monitoring_data = applianceGetBySp(RestURL.CLOUD_APPLICATIONS_MONITOR, self.sp2)
        res = []
        for ele in monitoring_data['subnets']:
            if ele['application'] == self.application_name:
                res.append(ele['advertized'].lower() == 'yes')
        self.step.genInfo('Saas monitor result: ' + str(monitoring_data))
        self.step.genStep('Verify all routes are advertized as YES')
        self.step.genInfo('advertised result list: ' + str(res))
        assert_true(res, "No entries on monitor page for " + self.application_name)
        assert_true(all(res), "all routes should be advertised in saas monitor page")
        routes_b = getGmsRestSession(RestURL.SUBNETS_ALL + '/{}?'.format(self.nepks[1]))
        self.step.genInfo('routes: ' + str(routes_b))
        self.step.genStep('Verify advertised routes')
        res = []
        for ele in routes_b['subnets']["NotSupported"]['entries']:
            if ele['state']['saasAppName'] == self.application_name:
                self.step.genInfo(self.application_name + " route: " + str(ele))
                res.append(ele['state']["nextHop"] != '' and ele['state']['ifName'] == 'wan1')
        self.step.genInfo('advertised routes list: ' + str(res))
        assert_true(res, "No route entries for " + self.application_name)
        assert_true(all(res), self.application_name + " routes should have nexthop and interface")

    def tearDown(self):
        self.step.genStep('Set rtt interval as 6min')
        allCloudRes = {"rtt_interval": 360}
        res = appliancePostBySp(RestURL.CLOUD_APPLICATIONS_CONFIG, allCloudRes, self.sp2)
        self.step.genStep('Set "Decrypt - Use CA Certificate"')
        self.data = {"config": {"signing": {}, "cert-substitution": True, "builtin_signing": True}}
        appliancePostBySp(RestURL.SSLSUBSTITUTECERT, self.data, self.sp2)
        self.changeSaasOptimizeAdvertiseOnAppliance(sps=[self.sp2], client_enabled=False, advertise_value=False,
                                                    rtt_threshold=10,
                                                    appName=self.application_name)
        super(TestSaasAppOptimizeAdvertiseTE807, self).tearDown()