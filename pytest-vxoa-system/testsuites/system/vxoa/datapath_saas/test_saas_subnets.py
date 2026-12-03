import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import pdb

pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_saas_enable_subnets
]
class TestSaaSEnableSubnets(TestCase):
    """
    vxoa-:Change the RTT for the SaaS app and verify subnets are advertized acordingly

    To get SaaS optimization 
    1) Enable SaaS on appliance
    2) Enable Advertize and optimize for an application
    3) Verify the subnets from the SaaS app are added 
    
    get appliance initial subnets, read saas files for saasIdx and servIdx, 
    get decimal IP ranges cooresponding to saasIdx ans servIdx from saas files
    verify subnets are in the final subnets
    author: ekundel
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.dd = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        appIndexs = self.dd['appIndexs']
        self.saasApp = self.dd['saasApp'][0]
        self.sps = []
        if appIndexs[0] != 'none':
            for appId in appIndexs:
                self.sps.append(ApMgmGlobals().getApplianceByIndex(appId))
        else: 
            self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spses = [ApplianceSession(x) for x in self.sps]
        list(map(lambda x: configSubnetsSharing(x, "enable"), self.spses))
        list(map(lambda x: configLocalSubnetsSharing(x, "enable"), self.spses))
            
        self.step.genInfo("Disable SaaS")
        self.disableSaaSServices()
        time.sleep(5) # wait for SaaS apps to be removed
        #pdb.set_trace()
        self.beyond819 = compareApplianceVersion(self.spses[0], '8.1.9')

    def test_SaaS_Subnets(self):
        self.step.genStep("Verify SaaS Subnets from CLI.")
        app = 0
        iSubs = self.getSubnets(app)
        self.step.genInfo("Subnets before SaaS Enable {0}".format(iSubs))

        self.step.genInfo("Enable SaaS and a SaaS Aplication")
        self.enableSaaSServices()
        time.sleep(10) # wait for SaaS apps to populate
        saasDomain = 'dropbox.com'  
        rtt = 500
        self.enableSaasApplication(app, self.saasApp, saasDomain, rtt)
        if self.beyond819:
            self.restartNodeJs()
        else:
            time.sleep(90)  # wait for SaaS subnets to get added
        self.step.genInfo("get final subnets")
        fSubs = self.getSubnets(app)
        self.step.genInfo("Subnets after SaaS Application Enable {0}".format(fSubs))
        assert_true(len(iSubs))
        assert_true(len(fSubs) > len(iSubs))

        sData = {}
        self.step.genStep("Verify reachable SaaS Subnets are added to subnets.")
        self.monitorSaasApplication(app, self.saasApp, sData)
        for sn in sData[self.saasApp]['subnet']:
            assert_true(sn, fSubs)

        # Lower the RTT below some SaaS application RTT's verify they are removed from the subnets table
        #rtt': [53, 50, 14, 82, 9, 11]
        x = sum(sData[self.saasApp]['rtt'])
        y = len(sData[self.saasApp]['rtt'])
        rtt = int(x/y) 
        
        self.enableSaasApplication(app, self.saasApp, saasDomain, rtt)
        if self.beyond819:
            self.restartNodeJs()
        else:
            time.sleep(90) # wait for SaaS subnets to get added

        self.step.genInfo("Get final subnets after reduced rtt")
        bSubs = self.getSubnets(app)

        # verify subnets were removed
        assert_true(len(bSubs))
        assert_true(len(fSubs) > len(bSubs))   

        sData = {}
        self.monitorSaasApplication(app, self.saasApp, sData)
        for rt, sub in zip(sData[self.saasApp]['rtt'], sData[self.saasApp]['subnet']):
            if rt <= rtt:
                assert_true(sub in bSubs)
            if rt > rtt:
                assert_true(sub not in bSubs)

        # increase RTT to find all possible Subnets and verify their actual RTT
        self.step.genInfo("Subnets testing done")
        
        
    def monitorSaasApplication(self, app, saasApp, sData):
        snList = []
        ipList = []
        rttList = []
        data = applianceGetBySp(RestURL.SAAS_OPT_MONITOR, self.sps[app])
        dList = data['subnets']
        for sn in dList:
            if sn['application'] == saasApp and sn['rtt'] != 9999:
                if not sData:
                    sData[saasApp] = dict() # multiple saasApp subnets, 
                snList.append(sn['subnet'])
                ipList.append(sn['ip_addr'])
                rttList.append(sn['rtt'])
        sData[saasApp]['subnet'] = snList
        sData[saasApp]['ip_addr'] = ipList
        sData[saasApp]['rtt'] = rttList
                
        return sData

    def restartNodeJs(self):
        """This is work as designed because fix in VXOA-51648: Customer ECV losing connection to
        orchestrator.TESTING to not trigger RTT calculation when configuration changed to avoid race condition
        with RTT calculation timer task. RTT calculation timer is one hour so the worst case, RTT  calculation
        will happen one hour later. """
        self.step.genStep("Restart Node.js.")
        for sess in self.spses:
            applianceCliToShell(sess)
            sess.execute("sc pm process node restart")
            applianceShellToCli(sess)
        list(map(lambda x: x.close(), self.spses))
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)
        self.spses = [ApplianceSession(x) for x in self.sps]

    def getSubnets(self, app):
        rList = []
        subNets = self.spses[app].execute('show subnet configured')
        sList = subNets.split('\r\n')
        for line in sList:
            ip = line.strip().split()[0]
            if re.match(r"^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})/(\d{1,2})$", ip):
                rList.append(ip)
        return rList

        
    def enableSaaSServices(self):
        self.step.genStep('Using CLI command to enable SaaS optimization on both appliances.')
        for i,sess in enumerate(self.spses):
            sess.execute("saas enable")
            sess.execute('saas ping-src-interface mgmt0')
        logger.info("enableSaaSServices")

    def disableSaaSServices(self):
        self.step.genStep('Using CLI command to disable SaaS optimization on both appliances.')
        for i,sess in enumerate(self.spses):
            sess.execute("saas disable")
        logger.info("disableSaaSServices")
        
    
    def enableSaasApplication(self, app, saasApp, saasDomain, rtt=500):
        # app is SP instance
        dData = {}
        lData = []
        for i in range(10):
            self.step.genInfo('Loop [%s]----Get Cloud Application' % (i))
            data = applianceGetBySp(RestURL.SAAS_OPT_CONFIG, self.sps[app])
            if 'application' in data: break
            time.sleep(5)
        # need to repackage the data dic with 'application' as an embedded list
        for k, v in data['application'].items():
            if ('domain' in v and saasDomain in v['domain']) or ('app_name' in v and saasApp in v['app_name']):
                v['enabled'] = True
                v['client_enabled'] = True
                v['rtt_threshold'] = rtt
            lData.append(v)
        dData['application'] = lData
        dData['rtt_interval'] = data['rtt_interval']
        dData['num_pings']    = data['num_pings']
        dData['user_modifed'] = data['user_modifed']
        dData['enable']       = data['enable']
        
        self.step.genInfo("Enable SaaS App: %s with RTT: %s for %s" % (saasApp, rtt, self.sps[app]['name']))
        appliancePostBySp(RestURL.SAAS_OPT_CONFIG, dData, self.sps[app])
        logger.info("enableSaasApplication")
        
    
    def tearDown(self):
        try:
            logger.info("****** Test Cleanup ******")
            self.disableSaaSServices()
            list(map(lambda x: x.close(), self.spses))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            logger.info('****** Test Complete ******')
   