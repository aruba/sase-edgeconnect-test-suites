import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_vlan,
    pytest.mark.test_avc_vlan_qos_src_dst_domain_traffic_to_traffic_class
]
class TestAVCVlanQosSrcDstDomainTrafficToTrafficClass(SystemVxoaAvcDomainTemp,TestCase):
    """
    VXOA-27737: Vlan - ACL - Verify QOS(src and dst domain name) can be used to classify the domain traffic to a traffic class
    #Enter a src and dst domain name, select VLan interface in the ACL policy, use the ACL in a QOS policy, verify it can be used to classify the domain traffic to a traffic class, check CLI, logs for errors
    author: jli
    """
    def init(self):
         self.isVLan = True

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
                sess.execute('access-list %s 10 permit matchstr vlan:lan0.%s,dst_dns:%s' % (self.acl_name, self.vlan_id, self.domain))
                sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
            else:
                self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name, app, self.domain))
                sess.execute('access-list %s 10 permit matchstr dst_dns:%s' % (self.acl_name, self.domain))
                sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name, app))
            sess.execute('qos-map map1 10 match acl %s' % self.acl_name)
            sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos trust-lan' % self.traffic_class_number)
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

    def test_AVCVlanQosSrcDstDomainTrafficToTrafficClass(self):
        self.systemVxoaAvcDomainTemp()
