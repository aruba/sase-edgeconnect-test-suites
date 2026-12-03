import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_mini,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_min_bandwidth_external_hairpin_outbound,
    pytest.mark.skip()
]
class TestShaperAbsoluteMinBandwidthExternalHairpinOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32491: External hairpinning with shaper

    author: yizhang
    #Disabling the Test case for Shaper_New Mini Regression Stabilization - Nithya
    """
    def init(self):
        self.max_bw = 20000
        self.sps_name = ['b', 'a', 'c']
        self.tgs_name = ['TG1', 'TG5']
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '1', '1', '1', '1']
        self.min_bw_pc = [10, 20, 30, 20, 10]
        self.min_bw_abs = [2500, 4500, 5000, 4500, 2500]
        # Flows couldn't occupy the full max bandwidth, maybe because the boost is enabled for the tunnel traffic.
        self.deviation = 0.1
        self.deviation_for_all = 0.1

    def getOtherBw(self):
        tunnel_name = "b_to_c"
        bw = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": tunnel_name, "filter": "0"}, self.sps[0])
        return [bw]

    def getExpBW(self):
        bw1 = max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0])  # 2500
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1])  # 4500
        bw3 = max(self.max_bw * self.min_bw_pc[2] / 100, self.min_bw_abs[2])  # 6000
        bw4 = max(self.max_bw * self.min_bw_pc[3] / 100, self.min_bw_abs[3])  # 4500
        bw5 = self.max_bw - bw1 - bw2 - bw3 - bw4  # 2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, self.max_bw]

    def addSubnets(self):
        self.step.genStep("Add subnets on ECVC.")
        self.spsessions[2].execute("subnet %s/32 nexthop %s" % (self.tb_params['TG5_DPIP'], self.tb_params['VR1-eth1']))
        self.spsessions[2].execute("subnet %s/32 nexthop %s" % (self.tb_params['TG6_DPIP'], self.tb_params['VR2-eth1']))
        self.step.genStep("Add subnets on ECVB.")
        self.spsessions[0].execute("subnet 0.0.0.0/0 nexthop %s dir from-wan" % self.tb_params['TG3_DPIP'])

    def delSubnets(self):
        for spsession in self.spsessions:
            subnets = spsession.execute("show subnet dump")
            cfg_subnets = re.findall('([0-9./]+|default) via ([0-9.]+).*CFG', subnets) + re.findall(r'^([0-9./]+|default) dev.*CFG', subnets, re.M)
            for sub in cfg_subnets:
                if len(sub) == 2:
                    spsession.execute("no subnet %s nexthop %s" % ('0.0.0.0/0' if sub[0] == 'default' else sub[0], sub[1]))
                else:
                    spsession.execute("no subnet %s" % ('0.0.0.0/0' if sub == 'default' else sub))

    def disableInternalHairpin(self, disable=True):
        self.step.genStep("%s internal hairpin." % ("Disable" if disable else "Enable"))
        self.spsessions[0].execute("system int-hairpin %s" % ('disable' if disable else "enable"))

    def createTunnels(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add tunnels a_to_b/b_to_a.")
        self.spsessions[1].execute("interface tunnel a_to_b create %s %s 32 auto gre" % (self.tb_params['SP1_APPIP'], self.tb_params['SP2_APPIP']))
        self.spsessions[1].execute("interface tunnel a_to_b ipsec enable")
        self.spsessions[1].execute("interface tunnel a_to_b admin up")
        self.spsessions[0].execute("interface tunnel b_to_a create %s %s 32 auto gre" % (self.tb_params['SP2_APPIP'], self.tb_params['SP1_APPIP']))
        self.spsessions[0].execute("interface tunnel b_to_a ipsec enable")
        self.spsessions[0].execute("interface tunnel b_to_a admin up")
        self.step.genStep("Add tunnels c_to_b/b_to_c.")
        self.spsessions[2].execute("interface tunnel c_to_b create %s %s 32 auto gre" % (self.tb_params['SP6_APPIP'], self.tb_params['SP5_APPIP']))
        self.spsessions[2].execute("interface tunnel c_to_b ipsec enable")
        self.spsessions[2].execute("interface tunnel c_to_b admin up")
        self.spsessions[0].execute("interface tunnel b_to_c create %s %s 32 auto gre" % (self.tb_params['SP5_APPIP'], self.tb_params['SP6_APPIP']))
        self.spsessions[0].execute("interface tunnel b_to_c ipsec enable")
        self.spsessions[0].execute("interface tunnel b_to_c admin up")
        self.verifyTunnelsUpCount([self.spsessions[0]], 2)

    def verifyExternalHairpinTraffic(self):
        tg_other = createSpecificTgInfos(['TG3'], 'full')
        cmd = "tcpdump -i eth1 host %s and host %s -c 4" % (self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'])
        logs = tg_other[0]['tgsess'].execute(cmd)
        time.sleep(20)
        tg_other[0]['tgsess'].execute("killall -9 tcpdump")
        tg_other[0]['tgsess'].close()
        self.step.genInfo(logs)
        assert_true(self.tgs[0]['datapath_ip'] in logs)
        assert_true(self.tgs[1]['datapath_ip'] in logs)

    def test_shaper_absolute_min_bandwidth_external_hairpin_outbound(self):
        self.createTunnels()
        self.addSubnets()
        self.disableInternalHairpin()

        self.systemVxoaShaperTemp()

        self.verifyExternalHairpinTraffic()

    def restore(self):
        self.delSubnets()
        self.disableInternalHairpin(False)
        deleteTunnel(self.spsessions)