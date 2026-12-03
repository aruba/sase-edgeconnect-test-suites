import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_ipsec_256bits,
    pytest.mark.test_ipsec_256bits_password
]
class TestIPSec256bitsPassword(TestCase):
    """
    vxoa-3021:Verify IPSec 256-bit keys encryption password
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
        self.tunnels = [getTunnelInfo(x)['name'] for x in self.spsessions]
        self.status = self.drive_data['status']
        self.remote_ips = []
        
    def __setPreSharedKeys(self, psks):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep('Configure Tunnel (%s)' % self.sps[num]['mgmt_addr'])
            dp_ip = self.tgs[1]['datapath_ip'] if num == 0 else self.tgs[0]['datapath_ip']
            remote_ip = re.findall(r'.*\.', dp_ip.strip())[0] + "20"
            self.remote_ips.append(remote_ip)
            mode = 'ipsec'
            self.step.genStep('Enter Mode "%s".' % mode)
            self.step.genStep('Enter new IPSec Pre-shared Key "%s".' % psks[num])
            # printCliError(sess.execute("interface tunnel %s %s enable" % (self.tunnels[num], mode)))
            printCliError(sess.execute("interface tunnel %s %s preshared-key '%s'" % (self.tunnels[num], mode, psks[num])))
        time.sleep(5)
    
    def __adminDownAndUpTunnel(self):
        # According to bug 22885, when tunnel is up, the new pre-shared key will take into effect 
        # immediately only by re-establishing tunnels (admin down and up) on both sides.
        for num, sess in enumerate(self.spsessions):
            for stat in ['down', 'up']:
                self.step.genStep('Admin %s tunnel.' % stat)
                printCliError(sess.execute("interface tunnel %s admin %s" % (self.tunnels[num], stat)))
    
    def __verifyAlarmDisplay(self, display, loops=12, interval=5):
        count = 0
        for num, sess in enumerate(self.spsessions):
            for i in range(loops):
                alarm = sess.execute("show alarms")
                if ("Tunnel state is Down" in alarm) == display:
                    count = count + 1
                    break
                time.sleep(interval)
        assert_equal(count, 2)
    
    def __verifyTunnelStatus(self, status):
        for i in range(10):
            self.step.genStep('Verify status is changed to "%s".' % status)
            response = getTunnelInfo(self.spsessions[0])
            if response['Oper'] == status:
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10)
        return False
    
    def __pingAndVerify(self):
        for num, tg in enumerate(self.tgs):
            fname = 'test.out'
            tg['tgsess'].execute('ping -c 5 %s > %s' % (self.remote_ips[num], fname))
            log = tg['tgsess'].execute('cat %s' % fname)
            self.step.genInfo(log)
            rval = re.findall(r'0% packet loss', log)
            assert_true(rval)
            tg['tgsess'].execute('rm -f %s' % fname)
    
    def test_IPSec256bitsPassword(self):
        key1 = genRandomChar(str_type="alphabet", length=8)
        key2 = genRandomChar(str_type="alphabet", length=8)
        self.step.genStep('Configure IPSec pre-shared keys with different value on appliances.')
        self.__setPreSharedKeys([key1, key2])
        self.step.genStep('Re-establish tunnels (admin down and up) on both sides.')
        self.__adminDownAndUpTunnel()

        if compareApplianceVersion(self.spsessions[0], "8.2.0"):
            self.step.genStep('Do not verify tunnel status is changed to down. ')
        else:
            self.step.genStep('Verify tunnel status is changed to "%s".' % self.status[0])
            assert_true(self.__verifyTunnelStatus(self.status[0]))
            self.step.genStep('Go to Alarms page, verify alarm is displayed.')
            self.__verifyAlarmDisplay(True)

        self.step.genStep('Configure IPSec pre-shared keys with same value on appliances.')
        self.__setPreSharedKeys([key1, key1])
        self.step.genStep('Verify tunnel status is changed to "%s".' % self.status[1])
        assert_true(self.__verifyTunnelStatus(self.status[1]))
        self.step.genStep('Go to Alarms page, verify alarm is removed.')
        self.__verifyAlarmDisplay(False)
        self.step.genStep('Send basic ping traffic from TG1 to TG2 and from TG2 to TG1. Verify no packets are lost.')
        self.__pingAndVerify()
        
    def tearDown(self):
        try:
            # Restore tunnel settings
            resetTunnel(self.spsessions, self.sps)
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
