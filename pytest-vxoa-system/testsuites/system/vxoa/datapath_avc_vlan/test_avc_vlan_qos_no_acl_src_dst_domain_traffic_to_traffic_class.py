import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_vlan,
    pytest.mark.test_avc_vlan_qos_no_acl_src_dst_domain_traffic_to_traffic_class
]
class TestAVCVlanQosNoAclSrcDstDomainTrafficToTrafficClass(SystemVxoaAvcDomainTemp,TestCase):
    """
    VXOA-27754: Vlan - No ACL - Verify QOS(src and dst domain name) can be used to classify the domain traffic to a traffic class
    #Enter a src and dst domain name, select VLan interface in the QOS policy, verify it can be used to classify the domain traffic to a traffic class, check CLI, logs for errors
    author: jli
    """
    def init(self):
         self.isVLan = True

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                deleteQoSPolicies(sess)
                self.step.genStep('Add QOS policy on appliance %s ' % app)
                sess.execute('qos-map map1 10 match matchstr vlan:lan0.%s,dst_dns:%s' % (self.vlan_id, self.domain))
                sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos trust-lan' % self.traffic_class_number)
            else:
                deleteQoSPolicies(sess)
                self.step.genStep('Add QOS policy on appliance %s ' % app)
                sess.execute('qos-map map1 10 match matchstr dst_dns:%s' % self.domain)
                sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos trust-lan' % self.traffic_class_number)
        time.sleep(3)

    def configRoutePolicy(self):
        # Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                deleteRoutePolicies(sess)
                self.step.genStep("Add route policy on appliance %s " % (app))
                sess.execute('route-map map1 10 match matchstr vlan:lan0.%s,dst_dns:%s' % (self.vlan_id, self.domain))
                sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            else:
                deleteRoutePolicies(sess)
                self.step.genStep("Add route policy on appliance %s " % (app))
                sess.execute('route-map map1 10 match matchstr dst_dns:%s' % self.domain)
                sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

    def test_AVCVlanQosNoAclSrcDstDomainTrafficToTrafficClass(self):
        self.systemVxoaAvcDomainTemp()
