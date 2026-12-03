import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_src_dst_domain_drop_traffic
]
class TestAVCRoutePolicySrcDstDomainDropTraffic(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4327:Verify route policy(src and dst domain name) can be used to drop the domain traffic
    #Enter a src and dst domain name in route policy, verify it can be used to drop the domain traffic, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.traffic_to_type = self.drive_data['traffic_to_type'][3]

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on ppliance B.')
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[1].execute('route-map map1 10 match matchstr dst_dns:%s' % self.domain)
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
        self.step.genStep('Check the flow by DNS port :%s' % self.port)
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes'))

    def test_AVCRoutePolicySrcDstDomainDropTraffic(self):
        self.systemVxoaAvcDomainTemp()
