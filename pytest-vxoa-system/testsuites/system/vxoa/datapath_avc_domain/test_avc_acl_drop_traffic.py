import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_acl_drop_traffic
]
class TestAVCAclDropTraffic(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4130:Verify ACL can be used to drop the domain traffic
    #Pos: Enter a domain name in the ACL policy, use the ACL in a route policy, verify it can be used to drop the domain traffic, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.traffic_to_type = self.drive_data['traffic_to_type'][3]
        self.tgb['tgsess'].execute(('echo "nameserver ' + lab_credentials.get('ip_0385') + '" > /etc/resolv.conf'))

    def configACLPolicy(self):
        self.step.genStep("Add a ACL %s and ACL policy on appliance B, set Domain with %s" % (self.acl_name,self.domain))
        self.spsessions[1].execute('access-list %s 10 permit matchstr either_dns:%s' % (self.acl_name,self.domain))
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on ppliance B.')
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[1].execute('route-map map1 10 match acl %s' % self.acl_name)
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

    def test_AVCAclDropTraffic(self):
        self.systemVxoaAvcDomainTemp()
