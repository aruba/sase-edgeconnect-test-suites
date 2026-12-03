import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_mtuautodiscovery,
    pytest.mark.test_mtu_auto_discovery
]
class TestMtuAutoDiscovery(TestCase):
    """
    vxoa-2938:Verify MTU Auto Discovery
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        # Login to tg1 & tg2
        self.tgs = createAllTgInfos()
        # Login to sp1 & sp2 CLI
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        resetTunnel(self.spsessions, self.sps)
        # Login to wanem
        self.wansession = createWanemCliSession()
        self.tunnels = [getTunnelInfo(x)['name'] for x in self.spsessions]
        self.def_mtu = self.drive_data['mtu'][0]
        self.set_mtu = self.drive_data['mtu'][1]
        self.exp_mtu = self.drive_data['mtu'][2]
        self.remote_ips = []
        
    def __enableAutoMTU(self):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep('Configure Tunnel (%s)' % self.sps[num]['mgmt_addr'])
            dp_ip = self.tgs[1]['datapath_ip'] if num == 0 else self.tgs[0]['datapath_ip']
            remote_ip = re.findall(r'.*\.', dp_ip.strip())[0] + "20"
            self.remote_ips.append(remote_ip)
            printCliError(sess.execute("interface tunnel %s mtu auto" % self.tunnels[num]))
    
    def __getAutoRediscoverMTUVal(self):
        # Get auto discover MTU value on the appliance which connects WANEM eth1
        # Use rest url to post a request to rediscover mtu
        param = {"tunnels":[self.tunnels[1]]}
        result = appliancePost(RestURL.TUNNELS_AUTO_DISCOVER_MTU, param, 'yes')
        self.step.genInfo(result)
        time.sleep(20)
        response = self.spsessions[1].execute("show interfaces tunnel %s configured" % self.tunnels[1])
        mtu = re.findall(r'MTU.*/(.*)', response)[0].strip()
        self.step.genInfo("Current MTU: %s." % mtu)
        return mtu
    
    def __pingAndVerify(self):
        for num, tg in enumerate(self.tgs):
            fname = 'test.out'
            tg['tgsess'].execute('ping -c 5 %s > %s' % (self.remote_ips[num], fname))
            log = tg['tgsess'].execute('cat %s' % fname)
            self.step.genInfo(log)
            rval = re.findall(r'0% packet loss', log)
            assert_true(rval)
            tg['tgsess'].execute('rm -f %s' % fname)
    
    def test_MtuAutoDiscovery(self):
        self.__getAutoRediscoverMTUVal()
        self.step.genStep('Enable tunnel "Auto MTU" option on both appliances.')
        self.__enableAutoMTU()
        self.step.genStep('Configure WANEM eth1 MTU to "%s".' % self.set_mtu)
        self.wansession.execute('ifconfig eth1 mtu %s' % self.set_mtu)
        self.step.genStep('Configure WANEM eth1 to 100ms delay.')
        cfgWanDelayLoss(self.wansession, "20000 20000 100 0", "20000 20000 0 0")
        time.sleep(20)
        self.step.genStep('Trigger rediscovery on appliance "%s".' % self.sps[1]['name'])
        act_mtu = self.__getAutoRediscoverMTUVal()
        self.step.genStep('Verify discovered MTU against WANEM MTU.')
        self.step.genInfo("Act mtu: %s, exp mtu: %s." % (act_mtu, self.exp_mtu))
        assert_equal(act_mtu, self.exp_mtu)
        self.step.genStep('Send basic ping traffic from TG1 to TG2 and from TG2 to TG1. Verify no packets are lost.')
        self.__pingAndVerify()
        
    def tearDown(self):
        try:
            # Restore tunnel settings
            resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
            # Restore WANEM delay
            cfgWanDelayLoss(self.wansession, "20000 20000 0 0", "20000 20000 0 0")
            # Remove module kwanem
            rmWanemDelay(self.wansession)
            self.wansession.execute('ifconfig eth1 mtu %s' % self.def_mtu)
            closeWanemCliSession(self.wansession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
