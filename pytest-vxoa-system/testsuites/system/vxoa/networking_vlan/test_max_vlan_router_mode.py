import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_router,
    pytest.mark.networking_vlan,
    pytest.mark.TestMaxVlanRouterMode,
    pytest.mark.skip()
]
class TestMaxVlanRouterMode(TestCase):
    """
    vxoa-3079:Increase VLAN to 20
    The purpose of this testcase is to test that user can add the maximum VLANs.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.max_subintfs = applianceGet(RestURL.SCALARS)['maxSubInterfaces']
    
    def __parseRouterRest(self, rest):
        '''
        Return: [[[if1,ipmask1,vlan1,nexthop1,label1],[if2,ipmask2,vlan2,nexthop2,label2]], # lan side
                 [[if3,ipmask3,vlan3,nexthop3,label3],[if4,ipmask4,vlan4,nexthop4,label4]]] # wan side
        '''
        lan_side = []
        wan_side = []
        for ifs in rest['modeIfs']:
            for ips in ifs['applianceIPs']:
                ifname = ifs['ifName']
                ip = ips['ip']
                vlan = str(ips['vlan']) if 'vlan' in ips else ''
                next_hop = '' if ips['wanNexthop'] == ('0.0.0.0') else ips['wanNexthop']
                if_entry = [ifname, ip, vlan, next_hop]
                if 'lanSide' in ips and ips['lanSide']:
                    lan_side.append(if_entry)
                else:
                    wan_side.append(if_entry)
        self.step.genInfo("Appliance IPs from REST: %s" % [lan_side, wan_side])
        return [lan_side, wan_side]
    
    def __configAndVerify(self, interface, vlan, msg):
        """
        Add sub-interfaces more than the maximum limit and verify corresponding error is displayed.
        interface: wan0/lan0
        vlan: True - configure with vlan, False - configure with no vlan
        msg: error msg
        """
        for i in range(self.max_subintfs+1):
            prefix = "%s.%s.%s" % (i+1,random.randint(0,255),random.randint(0,255))
            ip = "%s.20" % prefix
            nh = "%s.1" % prefix
            vlan = str(i+1) if vlan else ''
            if interface == 'wan0' and not vlan:
                response = self.spssession.execute("interface wan0:%s ip address %s /24 nexthop %s" % (i+1, ip, nh))
            elif interface == 'wan0' and vlan:
                response = self.spssession.execute("interface wan0.%s ip address %s /24 nexthop %s" % (vlan, ip, nh))
            elif interface == 'lan0' and not vlan:
                response = self.spssession.execute("system router rtr2 ip %s /24 nexthop %s" % (ip, nh))
            elif interface == 'lan0' and vlan:
                response = self.spssession.execute("system router rtr2 ip %s /24 nexthop %s vlan %s" % (ip, nh, vlan))
            if i == 20: break
            self.new_config.append([interface, ip, vlan, nh])
        self.step.genStep('Verify msg "%s" is returned.' % msg)
        assert_true(msg in response)
        rest_data = self.__parseRouterRest(applianceGet(RestURL.DEPLOYMENT))
        self.step.genStep('Verify only 20 sub-interfaces/vlans are created.')
        num = 0 if interface == 'lan0' else 1
        self.step.genInfo("New config: %s, rest data: %s." % (self.new_config, rest_data[num]))
        assert_true(assertRecordsEqual(self.new_config, rest_data[num]))
    
    def test_MaxVlanRouterMode(self):
        self.step.genStep('Switch to Router mode.')
        self.app = ApMgmGlobals.getAppliance()
        spssession = ApplianceSession(self.app) # Create app session
        assert_true(setSystemMode(spssession, 'router')) # Switch to Router mode via CLI
        spssession.close()
        self.spssession = ApplianceSession(self.app)
        
        self.step.genStep('Get original interface info.')
        self.old_config = self.__parseRouterRest(applianceGet(RestURL.DEPLOYMENT))
        
        self.step.genStep("Add more than 20 maximum WAN sub-interfaces.")
        self.new_config = [self.old_config[1][0]]
        self.__configAndVerify('wan0', False, self.drive_data['msg_max'][0])
        
        self.step.genStep("Add more than 20 maximum WAN vlans.")
        self.__configAndVerify('wan0', True, self.drive_data['msg_max'][2])
        
        self.step.genStep("Change to router in-line mode.")
        self.spssession.execute("system router rtr2 create interface lan0 lan")
        self.spssession.execute(("system router rtr2 ip " + lab_credentials.get('ip_0026') + " /24 nexthop " + lab_credentials.get('ip_0013')))
        self.spssession.execute("system routing inline")
        self.spssession.close()
        self.spssession = ApplianceSession(self.app)
        
        self.step.genStep("Add more than 20 LAN sub-interfaces.")
        self.new_config = [['lan0', (lab_credentials.get('ip_0026')), '', (lab_credentials.get('ip_0013'))]]
        self.__configAndVerify('lan0', False, self.drive_data['msg_max'][1])
        
        self.step.genStep("Add more than 20 LAN vlans.")
        self.__configAndVerify('lan0', True, self.drive_data['msg_max'][2])
        
    def tearDown(self):
        try:
            self.spssession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            spssession = ApplianceSession(self.app)
            setSystemMode(spssession, 'bridge') # Restore to Bridge mode
            spssession.close()

        
