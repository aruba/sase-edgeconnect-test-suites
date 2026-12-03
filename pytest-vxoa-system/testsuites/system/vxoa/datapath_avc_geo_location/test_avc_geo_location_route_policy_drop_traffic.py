import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route_min_reg,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_route_policy_drop_traffic
]
class TestAVCGeoLocationRoutePolicyDropTraffic(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4398:Verify route policycan be used to drop the location traffic
    #Enter a dest GEO Location name in a route policy, verify it can be used to drop the location traffic, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.traffic_to_type = self.drive_data['traffic_to_type'][3]

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on appliance B.')
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[1].execute('route-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
        self.spsessions[1].execute('route-map map1 10 set drop')
        time.sleep(3)

    def checkTcpdumpOnTG(self):
        '''
        [root@offshore1-tgb ~]# openssl s_client -connect login.microsoftonline.com:443
        gethostbyname failure
        connect:errno=0
        '''
        pass

    def verifyFlowsDetails(self):
        self.port = "53"
        self.step.genStep('Check the flow by DNS port :%s' % self.port)
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes'))

    def test_AVCGeoLocationRoutePolicyDropTraffic(self):
        self.systemVxoaAvcDomainTemp()
