import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.cli.flowscli import FlowsCli

pytestmark = [
    pytest.mark.datapath_sanity_vrrp,
    pytest.mark.TestVrrpEnableSubnetSharing
]
class TestVrrpEnableSubnetSharing(FlowsCli, TestCase):
    """
    vxoa-3567:VRRP - Enable subnet-sharing
    author: ytan
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.flowscli = FlowsCli()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # SPs
        self.sp_names = ['offshore3-vxa', 'offshore3-vxb', 'offshore3-vxb2']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tg_names = ['offshore3-tga', 'offshore3-tgb']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spa_wan0 = self.tb_para['vxa-wan0-ip']
        self.spb_wan0 = self.tb_para['vxb-wan0-ip']
        self.tnames=["spa_to_spb", "spb_to_spa"]
        deleteTunnel(self.spsessions)
        self.step.genStep("Delete all unuseful route policies")
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.port = ["5001"]

    def __verifyFlows(self, spsession):
        assert_true(self.flowscli.verifyFlowsCount(spsession, expected=1, loops=10, interval=10, ports=self.port))
        self.step.genInfo('Matched flows: %s' % self.flowscli.flows)
        assert_equal(self.flowscli.flows['Flows'][0]['tunnel'], self.tnames[0])

    def __generateTraffics(self):
        self.step.genStep("Send tcp traffic from tga to tgb on port: %s" % self.port)
        self.step.genInfo("tga: %s" % self.tgs[0])
        self.step.genInfo("tgb: %s" % self.tgs[1])
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.port, protocol="tcp")

    def test_VrrpEnableSubnetSharing(self):
        # Config WCCP and advertise tga subnet on spa
        self.step.genStep("Config WCCP and advertise tga subnet on spa")
        rows = self.sps[0]['init_script'].split('\r\n')
        cmds = [x for x in rows if x.strip().startswith('wccp') or x.strip().startswith('subnet')]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))

        # Config VRRP and advertise tgb subnet on spb and spc
        for sp in range(1,3):
            self.step.genStep("Config VRRP and advertise tgb subnet on %s" % self.sp_names[sp])
            rows = self.sps[1]['init_script'].split('\r\n')
            cmds = [x for x in rows if 'vrrp' in x or x.strip().startswith('subnet')]
            list(map(lambda x: self.spsessions[1].execute(x), cmds))

        self.step.genStep("Remove all exist tunnels between appliances")
        deleteTunnel(self.spsessions)
        self.step.genStep("Create tunnels between appliances")
        self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto udp" % (self.tnames[0], self.spa_wan0, self.spb_wan0))
        self.spsessions[0].execute("interface tunnel %s admin up" % self.tnames[0])
        self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto udp" % (self.tnames[1], self.spb_wan0, self.spa_wan0))
        self.spsessions[1].execute("interface tunnel %s admin up" % self.tnames[1])

        self.step.genStep("Reset route policy to default auto-opt")
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])

        self.step.genStep("Open appliance subnets page")
        self.step.genStep('select the "Use shared subnet information" checkbox and "Automatically include local subnets')
        for sess in self.spsessions:
            configSubnetsSharing(sess, status="enable")
            configLocalSubnetsSharing(sess, status="enable", side='both')

        self.step.genStep("Send traffic")
        self.__generateTraffics()
        time.sleep(30)
        self.step.genStep("verify the traffic is optimized (pass through tunnel)")
        self.__verifyFlows(self.spsessions[0])
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            # remove route/qos policies before reset tunnel
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
            # reset tunnel will fail if tunnel is in use
            resetTunnel(self.spsessions, self.sps)
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)