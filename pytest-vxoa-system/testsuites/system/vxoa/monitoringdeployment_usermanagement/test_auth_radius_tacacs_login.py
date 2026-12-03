import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.monitoringdeployment_usermanagement,
    pytest.mark.TestAuthRadiusTacacsAddDel,
    pytest.mark.skip()
]
class TestAuthRadiusTacacsAddDel(TestCase):
    """
    Verify add and delete entries in web page 'Administration - Auth/RADIUS/TACACS+'.
    author: ekundel
    Testlink: vxoa-2948, vxoa-2953
    Disabled: --Bug: VXOA-43318
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.radius_svr = self.drive_data['radius_svr']
        self.tacas_svr = self.drive_data['tacacs_svr']
    
    def __verifyLogin(self):
        """
        Verify user configured on RADIUS/TACACS+ Server can login appliance successfully.
        """
        retVal = 0
        spsession = ApplianceSession(self.host)
        # Run command "show whoami"
        match = spsession.execute(self.drive_data['cmd'][0])
        # Response:
        # show whoami
        # Current user: local1
        # Capabilities: admin
        spsession.close()
        self.step.genInfo(match)
        mList = match.split('\r\n')
        for line in mList:
            if self.drive_data["authServer"][0] in line:
                retVal = 1
        assert_true(retVal)
    
    def __setAuthServer(self, radius):
        """
        Set authentication server.
        radius: True/False; True - use RADIUS Server; False - use TACACS+ Server
        """
        self.step.genStep('Set the authentication order.')
        
        if radius:
            printCliError(self.spsession.execute("aaa authentication login default radius tacacs+ local"))
        else:
            printCliError(self.spsession.execute("aaa authentication login default tacacs+ radius local"))
        
        self.step.genStep('Set the authorization info.')
        printCliError(self.spsession.execute("aaa authorization map order remote-first"))
        printCliError(self.spsession.execute("aaa authorization map default-user admin"))   

        self.step.genStep('Delete previous servers.')
        printCliError(self.spsession.execute("no radius-server host %s" % self.radius_svr[0]))
        printCliError(self.spsession.execute("no tacacs-server host %s" % self.tacas_svr[0]))
        
        self.step.genStep('Set the values for the server.')
        
        if radius:
            self.step.genStep('Add radius server.')
            printCliError(self.spsession.execute("radius-server host %s auth-port %s key %s timeout %s retransmit %s" % (self.radius_svr[0], self.radius_svr[1], self.radius_svr[2], self.radius_svr[3], self.radius_svr[4])))
        else:    
            self.step.genStep('Add tacacs servers.')
            printCliError(self.spsession.execute("tacacs-server host %s auth-port %s auth-type %s key %s timeout %s retransmit %s" % (self.tacas_svr[0], self.tacas_svr[1], self.tacas_svr[2], self.tacas_svr[3], self.tacas_svr[4], self.tacas_svr[5])))
    
    def test_AuthRadiusTacacsAddDel(self):
        self.step.genStep('Setup Authentication Server.')
        self.host = dict(ApMgmGlobals.getAppliance())
        self.host['login'] = self.drive_data["authServer"][0] # username: local1
        self.host['password'] = self.drive_data["authServer"][1] # password: <redacted>
        
        self.__setAuthServer(True)
        self.step.genStep('Authenticate Radius User.')
        self.__verifyLogin()
        
        self.__setAuthServer(False)
        self.step.genStep('Authenticate Tacacs User.')
        self.__verifyLogin()
        
    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            printCliError(self.spsession.execute("aaa authentication login default local"))
            printCliError(self.spsession.execute("no radius-server host %s" % self.radius_svr[0]))
            printCliError(self.spsession.execute("no tacacs-server host %s" % self.tacas_svr[0]))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
