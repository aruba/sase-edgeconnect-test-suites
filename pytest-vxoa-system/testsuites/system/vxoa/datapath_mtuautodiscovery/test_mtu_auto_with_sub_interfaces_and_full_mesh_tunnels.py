import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import *

pytestmark = [
    pytest.mark.systemtest_vxoa_mtu,
    pytest.mark.datapath_mtuautodiscovery,
    pytest.mark.test_mtu_auto_with_sub_interfaces_and_full_mesh_tunnels
]
#@test(groups = ["systemtest_vxoa", "datapath_mtuautodiscovery", "test_mtu_auto_with_sub_interfaces_and_full_mesh_tunnels"], enabled = False)
class TestAutoMtuWithSubInterfacesAndFullMeshTunnels(FlowsHelpers, TestCase):
    """
    vxoa-3398:Verify Auto MTU with 20 sub interfaces and full mesh tunnels
    author: ekundel
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.apps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        # Login to sp1 & sp2 CLI
        self.spsessions = [ApplianceSession(x) for x in self.apps]
        # Login to tg1 & tg2
        self.tgs = createAllTgInfos()
        # Login to wanem
        self.wansession = createWanemCliSession()
        # Get the max tunnels and max interfaces
        self.scalars = applianceGet(RestURL.SCALARS)
        #self.max_tun = int(self.scalars['maxTunnels'])
        #self.max_num = int(self.scalars['maxSubInterfaces'])
        self.max_num = 2
        self.max_tun = 4
        # compare max_num**2 with max_tun to genIpPairs for createTunnels to avoid NoneType error of int_pairs
        self.max_tun = min(self.max_num ** 2, self.max_tun)
        # Get the Mtu from drive data
        self.defaultMtu = self.drive_data['switchMtu'][0]
        self.switchMtu = self.drive_data['switchMtu'][1]
        self.sys_mode = getSystemMode(self.spsessions[0])


    def test_mtuAutoWithSubInterfacesAndFullMeshTunnels(self):
        # set wanem to 1000 ms delay
        self.step.genStep("Set wanem to 1000 ms delay")
        #eth1_cfg, eth2_cfg: "'In Rate' 'Out Rate' 'Delay' 'Loss'", e.g. "20000 20000 0 0"
        cfgWanDelayLoss(self.wansession, "2000 2000 1000 0","2000 2000 0 0")

        self.step.genStep("Create sub interfaces")
        self.interfaces = self.createSubInterfaces(self.spsessions, self.max_num,self.sys_mode)

        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)

        # Create maximum tunnels on both ends
        # Ensure each interface is covered by tunnel(s)
        self.step.genStep("Create maximum tunnels on both ends")
        self.tunnels = self.createTunnels(self.spsessions, self.interfaces)

        # Print all log information
        for sess in self.spsessions:
            sess.execute('no cli session paging enable')

        # Ensure maximum tunnels are created, their status are up - active
        self.__verifyTunnelsUpCount(self.spsessions, self.max_tun)

        mtu1 = self.switchMtu  #'1324'
        mtu2 = self.switchMtu  #'1324'
        mtu3 = self.defaultMtu #'1500'
        mtu4 = self.defaultMtu #'1500'
        tunDesList = self.drive_data['tunDesList']

        for tunToDiscover in tunDesList:
            self.step.genStep("Setting discover tunnels to %s : Set wanem %s mtu1 %s and %s mtu2 %s" % (tunToDiscover, 'eth1', mtu1, 'eth2', mtu2))
            # set wanem MTU to 1324
            self.modWanemMtu(self.wansession, mtu1, mtu2)
            self.step.genStep("Set auto MTU for number of tunnels")
            self.step.genInfo('Setting: tunbug -t c m {0}'.format(tunToDiscover))
            self.getTunbug(self.spsessions[0], 'set', tunToDiscover) # cf['tunToDiscover']

            # Rediscover MTU
            # Get auto discover MTU value on the appliance which connects WANEM eth1
            self.step.genStep("Use rest url to post a request to rediscover mtu")
            param = {"tunnels":[self.tunnels[0]]}
            response = appliancePost(RestURL.TUNNELS_AUTO_DISCOVER_MTU, param, 'yes')
            self.step.genInfo(response)
            time.sleep(2)
            tunStats = self.getTunbug(self.spsessions[0], 'stats')
            time.sleep(2)
            mtus = self.getMtu(self.spsessions[0])
            self.step.genInfo(tunStats)
            self.step.genInfo("Current MTU: %s." % mtus)

            self.step.genStep("Parse the tunnel stats")
            tunRes = self.parseTunRes(tunStats)
            cnt = 0
            while cnt < 25 and ((mtu3 in mtus) or (mtu4 in mtus) or tunRes):
                self.step.genStep('Verify how many tunnels yet at desired MTU.')
                self.step.genInfo('Searching for MTU: {0} Count: {1}'.format(mtu2, cnt))
                tunStats = self.getTunbug(self.spsessions[0], 'stats')
                mtus = self.getMtu(self.spsessions[0])
                tunRes = self.parseTunRes(tunStats)
                self.step.genInfo(mtus)
                cnt += 1
            self.step.genInfo(tunStats)
            self.step.genInfo(mtus)
            assert_true(cnt!=25)

            self.step.genStep("Setting discover tunnels to %s : Set wanem %s mtu3 %s and %s mtu4 %s" % (tunToDiscover, 'eth1', mtu3,'eth2', mtu4))
            self.modWanemMtu(self.wansession, mtu3, mtu4)
            time.sleep(5)
            self.step.genStep("Use rest url to post a request to rediscover mtu")
            response = appliancePost(RestURL.TUNNELS_AUTO_DISCOVER_MTU, param, 'yes')
            self.step.genInfo(response)
            time.sleep(2)
            tunStats = self.getTunbug(self.spsessions[0], 'stats')
            time.sleep(2)
            mtus = self.getMtu(self.spsessions[0])
            self.step.genInfo(tunStats)
            self.step.genInfo("Current MTU: %s." % mtus)

            self.step.genStep("Parse the tunnel stats")
            tunRes = self.parseTunRes(tunStats)
            time.sleep(2)
            cnt = 0
            while cnt < 25 and ((mtu1 in mtus) or (mtu2 in mtus) or tunRes):
                self.step.genStep('Verify how many tunnels yet at desired MTU.')
                self.step.genInfo('Searching for MTU: 1500 Count: {0}'.format(cnt))
                tunStats = self.getTunbug(self.spsessions[0], 'stats')
                mtus = self.getMtu(self.spsessions[0])
                tunRes = self.parseTunRes(tunStats)
                self.step.genInfo(mtus)
                cnt += 1
            self.step.genInfo(tunStats)
            self.step.genInfo(mtus)
            assert_true(cnt!=25)
            time.sleep(2)
            self.step.genStep('Discover tunnels {0} end.'.format(tunToDiscover))

    def tearDown(self):
        try:
            self.step.genStep("Cleanup")
            self.step.genStep("Reset the mtu of wanem.")
            self.modWanemMtu(self.wansession,1500,1500)
            cfgWanDelayLoss(self.wansession, "2000 2000 0 0","2000 2000 0 0")
            self.step.genStep("Clear all tg information.")
            clearAllTgInfos(self.tgs)
            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.apps)
            self.step.genStep("Delete the sub interfaces.")
            self.deleteSubInterfaces(self.spsessions,self.sys_mode)
            list(map(lambda x: x.close(), self.spsessions))
            time.sleep(15)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def getMtu(self, sp_sess):
        try:
            cliCmd = 'show tunnel brief'
            cliRet = sp_sess.execute(cliCmd)

            outStr = cliRet.strip()
            outList = outStr.split('\r\n')
            out = []
            for outLine in outList:
                if 'MTU:' in outLine:
                    lList = outLine.split()
                    if len(lList) > 1:   # sometimes item doesn't exist
                        out.append(lList[1])
                    else:
                        out = ['MTUs not captured']                    
        finally:    
            self.step.genInfo('Get tunnel MTUs done')
            x = len(out)
            assert_true(x >=4,'Bad CLI MTU capture, len: {0}'.format(x))
        return out
            
    def modWanemMtu(self, wanem, mtu1='1500',mtu2='1500'):
        try:
            delay = 60
            # fixme may want to search for tunnel down to reduce delay
            self.step.genInfo("Set ifconfig %s mtu %s" % ('eth1', mtu1))
            self.step.genInfo("Set ifconfig %s mtu %s" % ('eth2', mtu2))
            wanem.execute("ifconfig {0} mtu {1}".format('eth1', mtu1))
            wanem.execute("ifconfig {0} mtu {1}".format('eth2', mtu2))
            wanem.execute("ifconfig {0} down".format('eth1'))
            wanem.execute("ifconfig {0} down".format('eth2'))

            self.step.genInfo('Network down, wait {0} seconds and bring up'.format(delay))
            time.sleep(delay)

            wanem.execute("ifconfig {0} up".format('eth1'))
            wanem.execute("ifconfig {0} up".format('eth2'))
            self.step.genInfo('Wait {0} seconds up'.format(60))
            time.sleep(60)
            self.__verifyTunnelsUpCount(self.spsessions, self.max_tun)
        finally:
            self.step.genInfo('MTU change to {0},{1} done'.format(mtu1, mtu2))

    def __verifyTunnelsUpCount(self, spsessions, max_tun, loops=30, interval=15):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify tunnels are created and up/active.")
        for session in spsessions:
            enough_tunnels = False
            for i in range(loops):
                res = session.execute_async("show tunnel summary")
                while True:
                    res = session.execute_completed()
                    if res: break;
                    time.sleep(1)
                self.step.genInfo(res)
                count = res.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == max_tun:
                    enough_tunnels = True
                    break
                time.sleep(interval)
            assert_true(enough_tunnels, "Expected number of up tunnels are not setup.")

    def getTunbug(self, sp_sess, mode='stats', tunToDiscover='1'):
        # tunbug c 2 n returns: n, how many yet and m, how many done
        # tunbug c 2 m returns stats in human readable form
        # tunbug -t c m i where i is how many tunnels to auto MTU on at a time
        retVal = 0
        try:    
            if mode == 'stats':
                msg = 'tunbug c2n'
                retVal = sp_sess.execute(msg)
                time.sleep(8)
            elif mode == 'set':
                msg = 'tunbug -t c m {0}'.format(tunToDiscover)
                retVal = sp_sess.execute(msg)
            else:
                msg = 'invalid mode'
                self.step.genInfo(msg)
        finally:
            self.step.genInfo(msg)
            self.step.genInfo('{0} {1} done'.format(msg, mode))
        return retVal

    def parseTunRes(self, y):
        try:
            results = re.findall(r'TUNNEL AUTO MTU STATE WAITING:.*?(\d+), RUNNING:.*?(\d+)', y)
            self.step.genInfo(results)
            waiting = results[0][0]
            running = results[0][1]
            tunRes = int(waiting) + int(running)
        except Exception as e:
            tunRes = 0
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genInfo('tunResult is {0}'.format(tunRes))
            self.step.genInfo("tunbug results done.")
        return tunRes
