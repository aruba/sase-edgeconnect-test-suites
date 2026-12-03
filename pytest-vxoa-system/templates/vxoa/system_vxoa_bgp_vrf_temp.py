import lab_credentials
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re
import time
from retry import  retry

class SystemVxoaBGPvrf(SystemVxoaVRFTemp):
    """
    author: vnatarajan
    """

    # Overload the 'init' method to initialize variables
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.vrf_init()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sps= ApMgmGlobals.getallAppliance()
        self.tg_names=self.drive_data['tg_list']
        self.vr_names=self.drive_data['VR_list']
        self.init()
        #self.spsessions = map(lambda x: ApplianceSession(x), self.sps)
        self.spsessions = self.allspsessions
        if self.vr_names != []: 
            self.vrs = createSpecificVRInfo(self.vr_names)
        if self.tg_names != []: 
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        self.nepk_list = self.getAllApplianceID(self.sps)

    def before(self):
        pass

    def after(self):
        pass

    def configbgp(self, appliance, vrfname='Default', gms=False, **data):
        d = {'rtr_id': (lab_credentials.get('ip_2633')), 'graceful_restart_en': 'false', 'enable': 'true',
             'enable_gms_marked': 'false', 'max_restart_time': 120, 'log_nbr_msgs': 'true',
             'remote_as_path_advertise': 'true', 'asn': 100, 'stale_path_time': 150}
        if data != {}:
            d.update(data)
        logging.info("BGP configuration to be applied:\n{}".format(d))
        vrf_id = self.get_segment_id(vrfname)        
        url='bgp/config/vrfs/{}/system'.format(vrf_id)
        if gms:
            nepk = self.getAllApplianceID([appliance])
            postGmsRestSession(GmsRestURL.BGP_CONFIG_VRF % (nepk[0], vrf_id), d)
            return True
        else:
            o = appliancePostBySp(url, d, appliance)
            self.step.genStep("{}".format(o))
            return True

    def GetBGP(self, appliance, vrfname='Default'):
        vrf_id = self.get_segment_id(vrfname)        
        url= '/bgp/config/vrfs/{}/system'.format(vrf_id)
        d=applianceGetBySp(url,appliance)
        return d

    def DisableBGP(self, appliance, vrfname='Default'):
        d=self.GetBGP(appliance,vrfname)
        d.update(enable='false')
        self.configbgp(appliance, vrfname, **d)

    def ConfigBGPNeighbour(self, appliance, vrfname='Default', **data):
        vrf_id = self.get_segment_id(vrfname)        
        url= '/bgp/config/vrfs/{}/neighbor'.format(vrf_id)
        o=applianceGetBySp(url,appliance)
        logging.info("Current BGP neighbour configuration:\n{}".format(o))
        # x={'enable': 'true', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br', 'import_rtes': 'true', 'export_map': 4294967295, 'next_hop_self': 'false', 'password': '', 'gms_marked': 'false', 'ka': 30, 'hold': 90, 'in_med': 0, 'lcl_interface': 'any', 'self': '<redacted-ip>', 'rtmap_outbound': 'default_rtmap_bgp_outbound_br', 'remote_as': 100, 'type': 'Branch'}
        x = {"bfd_desired": False, 'enable': True, "evpn": False, 'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
             'next_hop_self': False, 'password': '', 'gms_marked': False, 'ka': 30,
             'hold': 90, 'lcl_interface': 'any', 'self': (lab_credentials.get('ip_1714')),  "as_override": False, "store_received_routes": False,
             'rtmap_outbound': 'default_rtmap_bgp_outbound_br', 'remote_as': 100, 'type': 'Branch'}

        if data != {}:
            if data.get('n_ip')!=None:
                x.update(data)
                x.update({'self' : x['n_ip']})
                del x['n_ip']
            else:
                x.update(data)
        d={}
        d[x['self']]=x
        o.update(d)
        logging.info("BGP neighbour configuration to be configured:\n{}".format(o))
        url='bgp/config/vrfs/{}/neighbor'.format(vrf_id)
        o=appliancePostBySp(url,o,appliance)
        self.step.genStep("{}".format(o))
        return True

    def DeleteBGPNeighbor(self, appliance, neighbor, vrfname='Default'):
        vrf_id = self.get_segment_id(vrfname)
        url='bgp/config/vrfs/{}/neighbor/{}'.format(vrf_id,neighbor)
        o=applianceRestDeleteBySp(url,appliance)
        self.step.genStep("{}".format(o))
        return True

    def BgpNeighbour(self, appliance=None, ID=0):
        #"sample output: {'Local IP': '<redacted-ip>', 'State': '<redacted-ip>', 'Nbr IP': 'Established', 'ASN': '100', 'Router ID': '<redacted-ip>'}"
        if appliance == None:
            appliance=self.spsessions[0]
        k=["Local IP", "Nbr IP",  "Router ID", "ASN", "State"]
        p='(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)'
        r={}
        o=appliance.execute('show bgp segment {} neighbors'.format(ID))
        o=re.findall(p+'[ ]+'+p+'[ ]+'+p+'[ ]+[0-9]+[ ]+[a-zA-Z ]+',o)
        if o == []:
            return r
        for x in o:
            a=x.split()
            if len(a) > 5:
                a.insert(4,' '.join(a[4:len(a)]))
            r[a[1]]=dict(list(zip(k,a)))
        logging.info("{}".format(r))
        return r 
        
    def ValidateBGPStatus(self,Nbr_IP,appliance=None,vrf_name='Default',exp_state='Established',retry=10,wait=6):
        if appliance == None:
            appliance=self.spsessions[0]
        ID=self.get_segment_id(vrf_name)
        while(retry>0):
            o=self.BgpNeighbour(appliance,ID)
            if o == {} or o.get(Nbr_IP) == None or o[Nbr_IP]['State'] != exp_state: 
                time.sleep(6)
                retry=retry-1
                continue
            self.step.genStep("BGP peering state is as expected with {}".format(Nbr_IP))
            return True
        else:
            self.step.genStep("BGP peering state is not as expected with {}. Expected: {}\nActual o/p: {}".format(Nbr_IP,exp_state,o))
            return False

    def ConfigVR(self,cmd,VR=None):
        if VR==None:
            VR=self.vrs[0]
        self.step.genStep('CLI cmd to be configured:{}'.format(cmd))
        VR['vr_sess'].execute('config terminal')
        for c in cmd:
            o=VR['vr_sess'].execute(c)
            logging.info('{}'.format(o))
                
    def clear_bgp(self,VR):
        VR['vr_sess'].execute('terminal length 0')
        o=VR['vr_sess'].execute('show running-config | sec bgp')
        r=re.search('router bgp [0-9]+',o)
        if r != None:
            self.ConfigVR(['no '+r.group(),'exit'],VR)

    def show_vr_config(self,VR):
        for cmd in ['terminal length 0', 'show running-config | sec bgp', 'show running-config | sec route-map']:
            o=VR['vr_sess'].execute(cmd)
            logging.info('{}'.format(o))

    def Get_routes(self, appliance):
        #Update method to use appliance API instead of GMS
        if appliance is None:
            appliance = self.sps[0]
        o = getGmsRestSession(GmsRestURL.APPLIANCE)
        #Find hostname
        h = re.search('hostname ([^\r\n]+)', appliance['init_script'])
        if h == None:
            self.step.genStep("Failed to find hostname from init_script")
            return {}
        h = h.group(1)
        r = [x['nePk'] for x in o if h == x['hostName']]
        if len(r) != 1:
            return {}
        o = getGmsRestSession('subnets/all?nePk={}'.format(r[0]))
        self.step.genInfo('{}'.format(o))
        return o
    
    def verify_routes(self, appliance, prefix, vrf='Default', retry=10, wait=6, **data):
        if appliance is None:
            appliance = self.sps[0]
        id = self.get_segment_id(vrf)
        while (int(retry) > 0):
            subnet = self.Get_routes(appliance)
            if subnet.get('subnets') == None:
                retry = retry-1
                time.sleep(wait)
                continue
            p = subnet['subnets'][str(id)]['entries']
            n = [x for x in p if str(x['state']['prefix']) == prefix]
            if len(n) == 0:
                logging.info('Prefix {} is not found in route table'.format(prefix))
                retry = retry-1
                time.sleep(wait)
                continue
            elif data == {}:
                self.step.genStep("Prefix:{} found in route table".format(prefix))
                logging.info("route entries:{}".format(n))
                return True
            else:
                logging.info('Route entries for prefix:{}\n{}'.format(prefix,n))
                logging.info('Expected parameter:{}'.format(data))
                for x in n:
                    x = x['state']
                    for k in list(data.keys()):
                        if x.get(k) != None and str(x[k]) == str(data[k]):
                            continue
                        break
                    else:
                         self.step.genStep("Prefix:{} found in route table and having expected parameter:{}".format(prefix,data))
                         return True
                retry=retry-1
                logging.info("Route entries for prefix:{}\n{}".format(prefix,n))
                logging.info("Prefix {} doesn't have expected parameter:{}".format(prefix,data))
                logging.info("Wait for {} sec and retry".format(wait))
                time.sleep(wait)
        if 'n' not in locals() or len(n) == 0:
            self.step.genStep("Prefix {} is not found in route table".format(prefix))
            logging.info('Route table: {}'.format(subnet))
        else:
            self.step.genStep("Prefix {} doesn't have expected parameter:{}".format(prefix,data))
        return False
             
    def delete_BGPInboundRouteMap(self, sp_idx, rt_map=None):
        rtmap_inbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sps[sp_idx])
        logging.info("rtmap_inbound(get): %s" % rtmap_inbound)
        confgurd_rt_mp=list(rtmap_inbound.keys())
        if rt_map == None:
            exp_list = ["default_rtmap_bgp_inbound_pe", "default_rtmap_bgp_inbound_br"]
        else:
            exp_list=[x for x in confgurd_rt_mp if x not in rt_map]
        for key in list(rtmap_inbound.keys()):
            if key not in exp_list:
                rtmap_inbound.pop(key)
        logging.info("rtmap_inbound(post): %s" % rtmap_inbound)
        ret_bgp_in = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmap_inbound, self.sps[sp_idx])
        logging.info("ret_bgp_in: %s" % ret_bgp_in)
        time.sleep(5)

    def delete_BGPOutboundRouteMap(self, sp_idx, rt_map=None):
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[sp_idx])
        logging.info("rtmap_outbound(get): %s" % rtmap_outbound)
        confgurd_rt_mp=list(rtmap_outbound.keys())
        if rt_map == None:
            exp_list=["default_rtmap_bgp_outbound_br", "default_rtmap_bgp_outbound_pe"]
        else:
            exp_list=[x for x in confgurd_rt_mp if x not in rt_map]
        for key in list(rtmap_outbound.keys()):
            if key not in exp_list:
                rtmap_outbound.pop(key)
        logging.info("rtmap_outbound(post): %s" % rtmap_outbound)
        ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[sp_idx])
        logging.info("ret_bgp_out: %s" % ret_bgp_out)
        time.sleep(5)

    def GetVrBGProute(self, VR):
        VR['vr_sess'].execute('terminal length 0')
        r = VR['vr_sess'].execute('show ip bgp')
        o = r.split('\n')
        ix = [i for i, v in enumerate(o) if re.search('Network[ ]+Next Hop[ ]+Metric', v)]
        if ix == [] or len(ix) == (ix[0]+1):
            self.step.genStep('Route table is empty. BGP Route table:\n{}'.format(r))
            return []
        t = o[ix[0]+1:]
        r = []
        k = ['Status_codes','Network','Next_Hop', 'Metric']
        for e in t:
            a=dict(list(zip(k,e.split()[0:4])))
            r.append(a)
        return r

    def verify_VR_routes(self, VR, prefix, retry=10, wait=6, **data):
        self.step.genStep('Verifying BGP routes on the VR %s.' % VR['name'])
        while (retry > 0):
            route = self.GetVrBGProute(VR)
            if route == []:
                retry = retry-1
                time.sleep(wait)
                continue
            n = [x for x in route if x['Network'] == prefix]
            if len(n) == 0:
                logging.info('Network {} not found in routes'.format(prefix))
                retry = retry-1
                time.sleep(wait)
                continue
            elif data == {}:
                self.step.genStep('Actual network {}'.format(n[0]))
                return True
            else:
                self.step.genStep('Actual network {}'.format(n[0]))
                n=n[0]
                for k in list(data.keys()):
                    if n.get(k) != None and str(n[k]) == str(data[k]):
                        continue
                    else:
                         self.step.genStep('Either key {} not present or not matching with actual value.Expected:{}'.format(k,data[k]))
                         retry=retry-1
                         time.sleep(wait)
                         return False
            return True

    def GetASPath(self, VR, prefix):
        r = VR['vr_sess'].execute('show ip bgp')
        if prefix not in r:
            self.step.genStep('Prefix {} not found in bgp route table'.format(prefix))
            logging.info('route table\n{}'.format(r))
            return False
        else:
            o = r.split('\n')
            x = [v for i, v in enumerate(o) if re.search('Network[ ]+Next Hop[ ]+Metric',v)]
            p = x[0].find('Path')
            x = [v for i,v in enumerate(o) if re.search(prefix, v)]
            self.step.genStep('{}'.format(x))
            asp = re.search('[0-9 ]+',x[0][p:])
            if asp == None:
                self.step.genStep('No AS path found in route {}'.format(x[0]))
                return False
            return asp.group(0).strip()

    def ConfigSubnetsharePerVRF(self, appliance, vrfname='Default', **data):
        x = {"auto_subnet": {"vrf":{}}}
        d = {"add_local_asn":'true',"add_local_communities":'false',"add_local_lan":'true',"add_local_metric":50,"add_local_wan":'true',"local_asn_filter":'false',"local_communities":"","rtmap_to_subshare":"default_rtmap_to_subsh"}
        vrf_id = self.get_segment_id(vrfname)
        if data != {}:
            d.update(data)
        x["auto_subnet"]["vrf"].update({vrf_id : d})
        logging.info('{}'.format(x))
        o=appliancePostBySp(RestURL.SYSTEM, x, appliance)
        self.step.genInfo("{}".format(o))
        return True

    def ConfigureSubnetShareRoutemap(self,sp_idx,rt_map):
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[sp_idx])
        logging.info("subsharertmap_outbound(get): %s" % rtmap_outbound)
        rtmap_outbound.update(rt_map)
        logging.info("subsharertmap_outbound(post): %s" % rtmap_outbound)
        o = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, rtmap_outbound, self.sps[sp_idx])
        logging.info("subsharertmap: %s" % o)
        time.sleep(5)

    def VRcheckGracefulRestart(self,VR,neigh,restart_time=120,stale_path_time=150):
        VR['vr_sess'].execute('terminal length 0')
        r=VR['vr_sess'].execute('show ip bgp neighbors {}'.format(neigh))
        logging.info(r)
        o=re.search('Remote Restart timer is ([0-9]+) seconds',r)
        if o == None:
            logging.info("Graceful restart is not enabled")
            return False
        #Pending: add logic to verify stale_path_time
        #elif str(restart_time) == o.group(1) and str(stale_path_time) == o.group(2):
        elif str(restart_time) == o.group(1):
            logging.info("Graceful restart timer value matched")
            return True
        else:
            logging.info("Graceful restart timer value is matched\nExpected:{},{}\nActual:{}".format(restart_time,stale_path_time,r))
            return False

    def create_static_route(self, sp, vrf="Default", subnet="", nhop=("0.0.0.0"), interface="default", metric="50", dir="ANY", gms_marked=False):
        self.step.genStep("Configure static route for prefix %s in vrf %s on appliance %s" % (subnet, vrf, sp['name']))
        vrf_id = self.get_segment_id(segment=vrf)
        json_data = { 
            "prefix": {
                subnet : {
                    "nhop": {
                        nhop : {
                            "interface": { 
                                interface : {
                                    "comment": "",
                                    "metric": metric, 
                                    "dir": dir, 
                                    "gms_marked": gms_marked 
                                }
                            }
                        }
                    }
                }
            }
        }
        rest_url = RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
        appliancePostBySp(rest_url, json_data, sp)

    def delete_static_routes(self, sp, vrf='Default'):
        json_data = {}
        rest_url = RestURL.SUBNETS3_CONFIGURED
        if vrf != 'Default':
            vrf_id = self.get_segment_id(segment=vrf)
            rest_url=RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
        appliancePostBySp(rest_url, json_data, sp) 

    def clear_ospf(self,VR):
        VR['vr_sess'].execute('terminal length 0')
        o=VR['vr_sess'].execute('show running-config | sec ospf')
        r=re.search('router ospf [0-9]+',o)
        if r != None:
            self.ConfigVR(['no '+r.group(),'exit'],VR)

    def update_loopback(self, sp, data=None):
        if data == None:
            json_data = {}
        else:
            json_data=applianceGetBySp(RestURL.LOOPBACK, sp)
            for key,val in list(data.items()):
                if json_data.get(key) == None:
                   json_data[key] = val
                json_data[key].update(val)
            logging.info('{}'.format(json_data))
        appliancePostBySp(RestURL.LOOPBACK, json_data, sp) 

    def set_admindistance(self, appliance, data={}):
        url= '/adminDistance'
        o=applianceGetBySp(url,appliance)
        logging.info("Current adminDistance configuration:\n{}".format(o))
        o.update(data)
        o=appliancePostBySp(url,o,appliance)
        self.step.genStep("{}".format(o))
        return True

    def set_label(self, data={}):
        if data == {}:
            data={"wan":{"1":{"name":"MPLS","active":'true',"topology":0},"2":{"name":"Internet","active":'true',"topology":0},"3":{"name":"LTE","active":'true',"topology":0},"8":{"name":"MPLS2","active":'true',"topology":0},"9":{"name":"INET2","active":'true',"topology":0},"6":{"name":"MPLS1","active":'true',"topology":0},"7":{"name":"INET1","active":'true',"topology":0}},"lan":{"4":{"name":"Voice","active":'true',"topology":0},"5":{"name":"Data","active":'true',"topology":0}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)


    def traceroute_from_tg(self, tg, dst):
        #This proc runs traceroute command from tg and returns hops details.
        reg_p='(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)'
        o=tg['tgsess'].execute('traceroute -n {}'.format(dst))
        logging.info("Trace route output:{}".format(o))
        p=o.split('\n')
        i=1
        h=[]
        for x in p:
            x=x.strip()
            if x.startswith(str(i)): 
                i=i+1
                m=re.search(reg_p,x) 
                if m != None:
                    h.append(m.group())
                else:
                    h.append('*')
        if len(h) == 0: 
            logging.info("traceroute output is not in proper format: {}".format(o))
        return h

    def tearDown(self):
        self.step.genStep('Restore settings.')
        self.after()

    def Update_vrf_deployment(self, session, interface, vrf, vrf_zone_id=None):

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        if vrf_zone_id==None:
            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            zone_id = vrf_zone[str(vrf)]["0"]["id"]
        else:
            zone_id = vrf_zone_id
        for i in json_data["modeIfs"]:
            if i["ifName"] == interface:
                logger.info(i["applianceIPs"][0]["vrf"])
                for j in i["applianceIPs"]:
                    j["vrf"] = vrf
                    j["zone"] = zone_id
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)

    def Configure_Loop_Detection(self, appliance, **data):
        default_data = {"adv_loop_max_updates": 10, "adv_loop_interval": "900"}
        if data != {}:
            default_data.update(data)
        cfg = appliancePostBySp(RestURL.BGP_CONFIG_GLOBAL, default_data, appliance)
        self.step.genStep("{}".format(cfg))
        return True

    def add_static_route_in_vr(self, vr, cmd, delete=False):
        if delete:
            cmd = "no " + cmd
        self.ConfigVR([cmd, 'exit'], VR=vr)

    @retry(Exception, delay=15, tries=5)
    def verify_bgp_update_messages(self, session, **kwargs):
        """
        Verify BGP update messages in /var/log/messages
        """
        negative = kwargs.get("negative", False)
        peer = kwargs.get("peer")
        as_path = kwargs.get("as_path", None)
        nhop = kwargs.get("nhop", None)
        prefix = kwargs.get("prefix", None)
        is_version_940 = compareApplianceVersion(session, (lab_credentials.get('ip_0429')))
        applianceCliToShell(session)
        prefix_pattern = r"\: Added Routes List\:.*(\n.*){2}\: (\d+\.\d+\.\d+\.\d\/\d+)"
        if is_version_940:
            as_path_pattern = r"\:\s*AS Path List\:.*\n.*\: (\d+)"
        else:
            as_path_pattern = r"\: Path Attributes\:.*\n.*\:\s*AS Path List\:.*\n.*\: (\d+)"
        nhop_pattern = r"Next\sHop\:\s((\d+\.){3}\d+)"
        self.step.genStep("Verify BGP update message in /var/log/messages")
        # message_data = session.execute("grep -r 'BGP Update received from peer' /var/log/messages -3 | tail -15")
        update_count = int(session.execute("grep -i 'BGP Update received from peer' -c  /var/log/messages"))
        message_data = None
        if negative is False:
            data = session.execute("grep -i 'BGP Update received from peer' -A 15 /var/log/messages")
            update_msg_data = data.split("--")
            for log in update_msg_data:
                if prefix in log: message_data = log
            self.step.genInfo(message_data)
            if message_data is None:
                raise Exception("Retry to get message data from /var/log/messages")
            assert_true("BGP Update received from peer {}".format(peer) in message_data)
            if prefix is not None:
                actual_prefix = re.findall(prefix_pattern, message_data)[-1][1]
                assert_true(actual_prefix == prefix, "Error:Actual Prefix: {}, Expected_prefix: {}".format(actual_prefix, prefix))
            if as_path is not None:
                actual_as_path = re.findall(as_path_pattern, message_data)[-1]
                assert_true(actual_as_path == str(as_path), "Error:Actual as_path:{}, Expected_as-path:{}".format(actual_as_path, as_path))
            if nhop is not None:
                actual_nhop = re.findall(nhop_pattern, message_data)[-1][0]
                assert_true(actual_nhop == nhop, "Error:Actual nhop:{}, Expected nhop: {}".format(actual_nhop, nhop))
            applianceShellToCli(session)
        elif negative is True:
            self.step.genInfo("Wait for verifying no new BGP update messages")
            time.sleep(100)
            update_count_new = int(session.execute("grep -i 'BGP Update received from peer' -c  /var/log/messages"))
            assert_true(update_count_new <= update_count, "Error: BGP update messages found in log when disabled")
            applianceShellToCli(session)
        else:
            raise Exception("No BGP update message received in log")

    def delete_bgp_route_map(self, sp, map_names=[], map_type='bgp-inbound'):
        """
        Delete the bgp inbound/outbound route map
        map_type:  bgp-inbound, bgp-outbound
        """
        if map_type.lower() == 'bgp-inbound':
            url = RestURL.ROUTE_REDIST_MAP_BGP_IN
        elif map_type.lower() == 'bgp-outbound':
            url = RestURL.ROUTE_REDIST_MAP_BGP_OUT
        else:
            raise Exception("Please provide a valid route map type.")
        maps = applianceGetBySp(url, sp)
        for map_name in map_names:
            maps.pop(map_name, None)
        self.step.genStep('Removing the %s routes maps %s.' % (map_name, map_names))
        appliancePostBySp(url, maps, sp)

    def getIntfIP(self,sess,intf,cli_type='spcli'):
        self.step.genInfo("Get %s interface IP"%intf)
        if cli_type=="spcli":
            intf_detail= sess.execute('show interface %s brief'%intf)
            intf_ip = re.search('[IP | IPv4] address:\s+(\d+.\d+.\d+.\d+)',intf_detail).group(1)
        else:
            intf_detail = sess.execute('ifconfig %s' % intf)
            intf_ip = re.search('inet\s+(\d+.\d+.\d+.\d+)\s+netmask',intf_detail).group(1)
        return intf_ip

    @retry(Exception, delay=20, tries=5)
    def getVrBgpRoutes(self, vr_sess, full_details=False, community=False):
        o = vr_sess.execute('sh ip route bgp').split('\n')
        bgp_routes = [v for v in o if re.search('B\s+\d+.\d+.\d+.\d+', v)]
        routes = []
        if full_details:
            details_list = ['prefix', 'admin_distance', 'metric']
            for route in bgp_routes:
                details = route.split()
                prefix = details[1]
                admin_distance, metric = details[2][1:-1].split('/')
                route_details = [prefix, admin_distance, metric]
                if community:
                    community_in_vr = ''
                    details_list.append('community')
                    rt_o = vr_sess.execute('sh ip bgp %s' % prefix)
                    match = re.search(r'Community:(.*)', rt_o)
                    if match:
                        community_in_vr = match.group(1).strip().replace('\r', '')
                    route_details.append(community_in_vr)
                routes.append(dict(list(zip(details_list, route_details))))
        else:
            for route in bgp_routes:
                routes.append(route.split()[1])
        if len(routes) == 0:
            raise Exception("Retrying to get the routes from VR.")
        return routes

    def enableSubnetSharing_sps(self, sps=None, vrf='Default', add_local_lan=True, add_local_wan=True,
                                add_local_metric=50, rtmap_to_subshare="default_rtmap_to_subsh",
                                add_local_communities=False, local_communities="", local_asn_filter=False):
        self.step.genStep("Enabling Subnet sharing for all SPs")
        if sps is None:
            sps = self.sps
        segments = self.get_segments()
        for segment in segments:
            self.step.genInfo(segment)
            if segment["name"] == vrf:
                vrf_id = segment["id"]
                break
        subnet_data = {"auto_subnet": {"vrf": {vrf_id: {"add_local_lan": add_local_lan,
                                                        "add_local_wan": add_local_wan,
                                                        "add_local_metric": add_local_metric,
                                                        "rtmap_to_subshare": rtmap_to_subshare,
                                                        "add_local_communities": add_local_communities,
                                                        "local_communities": local_communities,
                                                        "local_asn_filter": local_asn_filter}}}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for all SPs")

    def getAllApplianceID(self, sps):
        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for sp in sps:
            mgmt_ip = sp['mgmt_addr']
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        nepk_list = ids
        self.step.genInfo("Appliance Nepk ids are {}.".format(nepk_list))
        return nepk_list

