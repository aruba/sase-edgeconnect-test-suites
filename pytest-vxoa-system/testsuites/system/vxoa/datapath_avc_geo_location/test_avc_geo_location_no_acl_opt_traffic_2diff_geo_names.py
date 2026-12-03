import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route_min_reg,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_no_acl_opt_traffic_2diff_geo_names
]
class TestAVCGeoLocationNoAclOptTraffic2DiffGeoNames(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4483:No ACL-Opt policies 1 for optimized,Opt policies 2 for not optimized
    #UUsing 4 port mode lan0, wan0, lan1, wan1, create a tunnel for each wan interface, create 2 Opt's with different dest GEO Location names in each 1 for optimized and 1 not optimized, verify it can control the location traffic opt and non-opt per Opt policies, check CLI, logs for errors
    author: jli
    """
    def init(self):
        self.acl_name2 = genRandomChar("alphabet", 8)
        self.domain_baidu = self.drive_data['domain'][1]
        self.geo_location2 = self.drive_data['geo_location'][1]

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

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Add Opt policy 1 on appliance %s " % (app))
            sess.execute('opt-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            self.step.genStep('Opt policies 1 for optimized')
            sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')

            self.step.genStep("Add Opt policy 2 on appliance %s " % (app))
            sess.execute('opt-map map1 20 match matchstr dst_geo:"%s"' % self.geo_location2)
            self.step.genStep('Opt policies 2 for not optimized')
            sess.execute('opt-map map1 20 set protocol-specific none network-memory balanced payload disable header disable tcp disable')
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
            sess.execute('route-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % tunnel_0)
            sess.execute('route-map map1 20 match matchstr dst_geo:"%s"' % self.geo_location2)
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % tunnel_1)
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.header_compression = 'Yes'
        self.payload_compression = 'Yes'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='Optimization'))


    def test_AVCGeoLocationNoAclOptTraffic2DiffGeoNames(self):
        self.systemVxoaAvcDomainTemp()
