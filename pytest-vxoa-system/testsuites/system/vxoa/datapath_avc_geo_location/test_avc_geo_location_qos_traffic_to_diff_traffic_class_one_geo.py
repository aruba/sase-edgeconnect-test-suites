import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_qos_traffic_to_diff_traffic_class_one_geo
]
class TestAVCGeoLocationQosTrafficToDiffTrafficClassOneGeo(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4468:Verify QOS (1 GEO Location) can be used to classify the Geo traffic to different traffic classes
    #Enter a dest Geo names in 2 ACL policies, use the ACLs in seperate Qos policy rules to specify different traffic classes, verify it can be used to classify the Geo traffic to specific traffic class's per WAN QOS, logs for errors
    author: xkong
    """
    def init(self):
        self.acl_name2 = genRandomChar("alphabet", 8)
        self.domain_baidu = self.drive_data['domain'][1]
        self.lan_dscp_configured = self.drive_data['lan_dscp_configured'][1]
        self.wan_dscp_configured = self.drive_data['lan_dscp_configured'][1]
        self.lan_dscp_configured2 = self.drive_data['lan_dscp_configured'][2]
        self.wan_dscp_configured2 = self.drive_data['lan_dscp_configured'][2]

    #Create IPSec Tunnel between SP1 and SP2
    def createIPSecTunnels(self):
        spa_wan0 = self.tb_para['SP1_APPIP']
        spb_wan0 = self.tb_para['SP2_APPIP']
        spa_wan1 = self.tb_para['SP3_APPIP']
        spb_wan1 = self.tb_para['SP4_APPIP']
        interfacesPairs = [[spa_wan0, spb_wan0],[spa_wan1, spb_wan1]]
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create two tunnels on appliance A and B.')
        tunnel_names = []
        int_pairs = interfacesPairs
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            for pair in int_pairs:
                local_ip = pair[0] if i == 0 else pair[1]
                remote_ip = pair[1] if i == 0 else pair[0]
                tunnel_name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
                tunnel_names.append(tunnel_name)
                sess.execute("interface tunnel %s create %s %s" % (tunnel_name, local_ip, remote_ip))
                sess.execute("interface tunnel %s admin up" % tunnel_name)
        return tunnel_names

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set dest GEO-Location with %s" % (self.acl_name,app,self.geo_location))
            sess.execute('access-list %s 10 permit matchstr dst_geo:"%s"' % (self.acl_name,self.geo_location))

            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set dest GEO-Location with %s" % (self.acl_name2,app,self.geo_location))
            sess.execute('access-list %s 10 permit matchstr dst_geo:"%s"' % (self.acl_name2,self.geo_location))
        time.sleep(3)

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name, app))
            sess.execute('qos-map map1 10 match acl %s' % self.acl_name)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos %s wan-qos %s' %(self.lan_dscp_configured, self.wan_dscp_configured))
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name2, app))
            sess.execute('qos-map map1 20 match acl %s' % self.acl_name2)
            sess.execute('qos-map map1 20 set traffic-class 2 lan-qos %s wan-qos %s' %(self.lan_dscp_configured2, self.wan_dscp_configured2))
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            tunnel_0 = self.tunnelName[0]
            tunnel_1 = self.tunnelName[1]
            if i != 0:
                tunnel_0 = self.tunnelName[2]
                tunnel_1 = self.tunnelName[3]
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % tunnel_0)
            sess.execute('route-map map1 20 match acl %s' % self.acl_name2)
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % tunnel_1)
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

    def after(self):
        self.abortOpensslFlows()
        time.sleep(5)
        for i,spsession in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep('Delete ACL %s policy on appliance %s' % (self.acl_name,app))
            spsession.execute("no qos-map map1 10")
            spsession.execute("no route-map map1 10")
            spsession.execute("no access-list %s" % self.acl_name)
        self.traffic_class_number = '2'
        self.lan_dscp_configured = self.lan_dscp_configured2
        self.wan_dscp_configured = self.wan_dscp_configured2
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20',other_app='no', policy='QoS'))

    def test_AVCGeoLocationQosTrafficToDiffTrafficClassOneGeo(self):
        self.systemVxoaAvcDomainTemp()

