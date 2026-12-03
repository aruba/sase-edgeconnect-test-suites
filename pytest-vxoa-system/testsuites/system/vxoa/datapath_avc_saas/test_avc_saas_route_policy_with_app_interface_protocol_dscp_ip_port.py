import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_route_policy_with_app_interface_protocol_dscp_ip_port
]
class TestAVCSaasRoutePolicyWithAppInterfaceProtocolDscpIpPort(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4545:Route policy,use:Aplication, Interface, Protocol, DSCP, IP/Subnet,Port,verify match
    #Enter a dest SaaS application name in the route policy, verify, RP fields: Application, Interface, Protocol, DSCP, IP/Subnet,Port, check CLI, logs for errors
    author: xkong
    """
    def configRoutePolicy(self):
        self.beyond816 = compareApplianceVersion(self.spsessions[0], "8.1.6")
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            app = 'A'
            if i != 0:
                app = 'B'
                sess.execute(('route-map map1 10 match matchstr dst_service:%s,either_ip:' + lab_credentials.get('ip_2165') + '/32,dscp:be,protocol:ip,application:%s') % (self.saas_application_name,self.saas_application_name))
                #sess.execute('route-map map1 10 match matchstr application:%s,dscp:be,protocol:ip,src_ip:0.0.0.0/0,dst_ip:%s/24,dst_service:%s' % (self.saas_application_name if self.beyond816 else 'https',self.tga_src_ip,self.saas_application_name))
            else:
                sess.execute(('route-map map1 10 match matchstr application:%s,dscp:be,protocol:ip,src_ip:%s/24,dst_ip:0.0.0.0/0,dst_service:%s') % (self.saas_application_name if self.beyond816 else 'https',self.tga_src_ip,self.saas_application_name))
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def test_AVCSaasRoutePolicyWithAppInterfaceProtocolDscpIpPort(self):
        self.systemVxoaAvcDomainTemp()
