import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_community,
    pytest.mark.Test_BGP_Community_TC_29
]
class Test_BGP_Community_TC_29(SystemVxoaBGPCommunityTemp, TestCase):
    """
    VXOA-50117: BGP Communities - TC29: We support up to maximum 10 community strings.

    TC29: We support up to maximum 10 community strings.You should see following expected behavior:

          1.When appliance learns route with 10 communities,
          it will not tag its own configured communities during subnet share.

          2.Let say, you have one community configured in the appliance, now it learns route with 9 communities,
          in this case, appliance will advertise 9 (learned) + 1 (configured within appliance) to remote SP peers.

          3.Let say, appliance has three communities configured; it learns route with 8 communities.
          Appliance will not add any communities (since 8 + 3 = 11, and max is 10) during sub share.
          It will only advertise learned 8 communities to remote SP peers.

          Basically, MAX 10 communities will be advertised.

    author: jhuang
    """
    def init(self):
        self.vr_and_sp_setup = 1
        self.vr_and_sp_reset = 1
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '567:8901']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '890:12345']
            }
        }

    def __configVR2Comunity(self, vr2_comm=''):
        # self.vr2_comm = '1:11 2:22 3:33 4:44 5:55 6:66 7:77 8:88 9:99 10:10'
        self.step.genStep("Config route map on %s to send-community: %s" % (self.vr_names[1], vr2_comm))
        ret = self.vrs[1]['vr_sess'].execute("sh run | sec route-map HJR permit 10")
        self.step.genInfo(ret)
        self.vrs[1]['vr_sess'].execute("", timeout=120)
        self.vrs[1]['vr_sess'].execute("conf t")
        self.vrs[1]['vr_sess'].execute("route-map HJR permit 10")
        self.vrs[1]['vr_sess'].execute("no set community")
        if vr2_comm != '':
            self.vrs[1]['vr_sess'].execute("set community %s" % vr2_comm)
        self.vrs[1]['vr_sess'].execute("exit")
        self.vrs[1]['vr_sess'].execute("router bgp %s" % self.bgp_on_vr['1']['asn'])
        self.vrs[1]['vr_sess'].execute("neighbor %s remote-as %s" % (self.ecva_wan1, self.bgp_on_sp['0']['config'][1]))
        self.vrs[1]['vr_sess'].execute("neighbor %s send-community" % self.ecva_wan1)
        self.vrs[1]['vr_sess'].execute("neighbor %s route-map HJR out" % self.ecva_wan1)
        self.vrs[1]['vr_sess'].execute("end")
        time.sleep(15)
        ret2 = self.vrs[1]['vr_sess'].execute("sh run | sec route-map HJR permit 10")
        self.step.genInfo(ret2)
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

    def additionalTestingAndValidation(self):
        self.step.genStep("1.When appliance learns route with 10 communities")
        self.step.genStep("it will not tag its own configured communities during subnet share.")

        vr2_comm_10 = '1:11 2:22 3:33 4:44 5:55 6:66 7:77 8:88 9:99 10:10'
        self.__configVR2Comunity(vr2_comm_10)
        bgp_route = self.bgp_on_vr['1']['subnet']
        exp_comm = vr2_comm_10.replace(' ', ',')
        self.step.genStep("BGP route: %s, exp_comm: %s" % (bgp_route, exp_comm))
        ret = self.BGPCli.verifyTagBGPCommunities(self.spsessions[1], bgp_route, exp_comm, True)
        assert_true(ret)

        self.step.genStep("2.If we have configured one community on sp1, and bgp learned routes with 9 communities")
        self.step.genStep("Appliance will advertise 9 (learned) + 1 (configured) to remote SP peers.")
        sp1_comm_1 = '51:52'
        self.spsessions[0].execute('system auto-subnet local-communities %s' % sp1_comm_1)
        self.spsessions[0].execute('wr m')
        time.sleep(15)
        vr2_comm_9 = '1:11 2:22 3:33 4:44 5:55 6:66 7:77 8:88 9:99'
        self.__configVR2Comunity(vr2_comm_9)
        bgp_route = self.bgp_on_vr['1']['subnet']
        exp_comm = "%s,%s" % (vr2_comm_9.replace(' ', ','), sp1_comm_1)
        self.step.genStep("BGP route: %s, exp_comm: %s" % (bgp_route, exp_comm))
        ret = self.BGPCli.verifyTagBGPCommunities(self.spsessions[1], bgp_route, exp_comm, True)
        assert_true(ret)

        self.step.genStep("3.If we have configured three communities on sp1, and bgp learned route with 8 communities")
        self.step.genStep("Appliance will not add any communities (since 8 + 3 = 12, and max is 10) during sub share.")
        sp1_comm_3 = '51:52,61:62,71:72'
        self.spsessions[0].execute('system auto-subnet local-communities %s' % sp1_comm_3)
        self.spsessions[0].execute('wr m')
        time.sleep(15)
        vr2_comm_8 = '1:11 2:22 3:33 4:44 5:55 6:66 7:77 8:88'
        self.__configVR2Comunity(vr2_comm_8)
        bgp_route = self.bgp_on_vr['1']['subnet']
        exp_comm = vr2_comm_8.replace(' ', ',')
        self.step.genStep("BGP route: %s, exp_comm: %s" % (bgp_route, exp_comm))
        ret = self.BGPCli.verifyTagBGPCommunities(self.spsessions[1], bgp_route, exp_comm, True)
        assert_true(ret)

        self.step.genStep("Basically, MAX 10 communities will be advertised.")

    def after(self):
        self.configSubnetSharedOnSP()
        self.__configVR2Comunity('')

    def test_BGP_Community_TC_29(self):
        self.systemVxoaBGPCommunityTemp()
