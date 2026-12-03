import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_src_dst_domain_with_app_interface_protocol_dscp_Ip
]
class TestAVCRoutePolicySrcDstDomainWithAppInterfaceProtocolDscpIp(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4329:Verify RP (src and dst domain name) fields: Application, Interface, Protocol, DSCP, IP/Subnet,Port
    #Enter a src and dst domain name in route policy, verify, ACL fields: Application, Interface, Protocol, DSCP, IP/Subnet,Port, check CLI, logs for errors
    author: xkong
    """
    def configRoutePolicy(self):
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add route policy rule on appliance %s, set Domain with %s" % (app, self.domain))
                sess.execute('route-map map1 10 match matchstr application:%s,dscp:be,protocol:ip,vlan:lan0,src_ip:%s/24,dst_ip:0.0.0.0/0,dst_dns:%s' % (self.app_definition_name,self.tgb_src_ip,self.domain))
            else:
                self.step.genStep("Add route policy rule on appliance %s, set Domain with %s" % (app, self.domain))
                sess.execute('route-map map1 10 match matchstr application:%s,dscp:be,protocol:ip,vlan:lan0,src_ip:0.0.0.0/0,dst_ip:%s/24,dst_dns:%s' % (self.app_definition_name,self.tgb_src_ip,self.domain))
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def test_AVCRoutePolicySrcDstDomainWithAppInterfaceProtocolDscpIp(self):
        self.systemVxoaAvcDomainTemp()
