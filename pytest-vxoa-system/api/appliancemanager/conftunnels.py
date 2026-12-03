from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL
from api.common.table import Table as NewStyleTable
import logging
logger=logging.getLogger(__name__)

class ConfTunnels(ApplianceMgmt):
    def __init__(self,default_view=True):
        super(ConfTunnels, self).__init__(["Configuration", "Tunnels"])
        self.default_view = default_view
        if default_view:
            self.el = self.be.el['vxoa_conf_app_tunnel']
            self.tb(index=self.el['table a_name'])
        else:
            self.el = self.be.el['vxoa_conf_app_tunnel_pt']
            self.pt_tb = self.tb(table=self.be.icon(attr=self.el['icon ps_id']).xpath,index=self.el['table pt_pt_tunnel'])
    
    def genVariableHeader(self,default_view=True):
        self.max_bw = str(applianceGet(RestURL.SCALARS)['maxWanBandwidth'])
        if default_view:
            if "%s" in self.el['table a_max_bw']:
                self.el['table a_max_bw'] = self.el['table a_max_bw'] % self.max_bw
        else:
            if "%s" in self.el['table pt_max_bw']:
                self.el['table pt_max_bw'] = self.el['table pt_max_bw'] % self.max_bw
                
    def del_tunnel(self):
        tb_data = self.tb.data()
        listdata = len(tb_data)
        i=0
        while i <listdata:
            self.be.icon(attr=self.el['icon close'], section=self.tb.table).click(1)
            self.be.button(ui_name=self.el['button del_dp_tun'],section=self.be.text(ui_name=self.el['text delete'])).click(5)
            i = i+1
        
    def parseTunnelsRest(self, other_app='no'):
        el = self.be.el['vxoa_conf_app_tunnel']
        tls_data = applianceGet(RestURL.TUNNELS, other_app='no')
        status_data = applianceGet(RestURL.TUNNELS_CONFIG_AND_STATE, other_app='no')
        tcl = []
        for k in list(status_data.keys()):
            for t in list(tls_data.keys()):
                if t == k:
                    if t != "default" and t!= "pass-through" and t!="pass-through-unshaped":
                        db_status = status_data[k]['status'].lower()
                        if 'up' in db_status:
                            real_db_status = str(db_status)[0:2]
                        elif 'down' in db_status:
                            real_db_status = str(db_status)[0:4]
                        tcl.append([tls_data[t]['alias'],tls_data[t]['admin'],real_db_status,tls_data[t]['auto_mtu'],tls_data[t]['source'],
                            tls_data[t]['destination'],tls_data[t]['max_bw_auto'],str(tls_data[t]['max_bw'])+"(Auto)",
                            tls_data[t]['mode'][0:3].upper() + tls_data[t]['mode'][3:]])
        return tcl
        
    def parsePtTunnels(self,other_app='no'):
        el = self.be.el['vxoa_conf_app_tunnel_pt']
        pt_data = applianceGet(RestURL.THIRD_PARTY_TUNNELS_CONFIG, other_app)
        status = applianceGet(RestURL.THIRD_PARTY_TUNNELS_STATE, other_app)
        result = []
        for t in list(status.keys()): 
            for y in list(pt_data.keys()):
                if y == t:
                    real_status =  status[t]['oper'].lower()
                    if 'up' in real_status:
                        real_db_status = str(real_status)[0:2]
                    elif 'down' in real_status:
                        real_db_status = str(real_status)[0:4]
                    max_data = status[t]['cur_max_bw']           
                    if pt_data[y]['mode'] == "gre_ip":
                        real_mode = 'GRE'
                    elif pt_data[y]['mode'] =="ipsec_ip":
                        real_mode = "IPSec"
                    else:
                        real_mode = "No Encap"
                    if pt_data[y]['max_bw_auto'] == True:
                        if pt_data[y]['destination'] == "0.0.0.0":
                            pt_data[y]['destination'] = ""
                        result.append([pt_data[y]['alias'],pt_data[y]['admin'],real_db_status,pt_data[y]['source'],pt_data[y]['destination'],real_mode,
                            pt_data[y]['nat_mode'].lower(),pt_data[y]['peername'],pt_data[y]['max_bw_auto'],str(max_data)+"(Auto)"])
                    else:
                        if pt_data[y]['destination'] == "0.0.0.0" :
                            pt_data[y]['destination'] = ""
                        result.append([pt_data[y]['alias'],pt_data[y]['admin'],real_db_status,pt_data[y]['source'],pt_data[y]['destination'],real_mode,
                             pt_data[y]['nat_mode'].lower(),pt_data[y]['peername'],pt_data[y]['max_bw_auto'],str(max_data)])
        return result

    #default values    
    def parseTunnelsTCADefaultRest(self, rest):
        results = []
        for key in list(rest.keys()):
            name = rest[key]['UI']['descr'][7:]
            units = rest[key]['UI']['units']
            if "%" in units:
                if "tenth %" in units:
                    rr = str(int(rest[key]['dft']['rising']['raiseVal'])/10) + "%"
                    rc = str(int(rest[key]['dft']['rising']['clearVal'])/10) + "%"
                    fr = str(int(rest[key]["dft"]["falling"]["raiseVal"])/10) + "%"
                    fc = str(int(rest[key]["dft"]["falling"]["clearVal"])/10) + "%"
                
                else:
                    rr = str(rest[key]['dft']['rising']['raiseVal']) + "%"
                    rc = str(rest[key]['dft']['rising']['clearVal']) + "%"
                    fr = str(rest[key]["dft"]["falling"]["raiseVal"]) + "%"
                    fc = str(rest[key]["dft"]["falling"]["clearVal"]) + "%"
            else:
                rr = str(rest[key]['dft']['rising']['raiseVal']) + " " + rest[key]['UI']['units']
                rc = str(rest[key]['dft']['rising']['clearVal']) + " " + rest[key]['UI']['units']
                fr = str(rest[key]["dft"]["falling"]["raiseVal"]) + " " + rest[key]['UI']['units']
                fc = str(rest[key]["dft"]["falling"]["clearVal"]) + " " + rest[key]['UI']['units']
                
            rs = str(rest[key]["dft"]["rising"]["sustain"] + 1)
            ri = rest[key]["dft"]["rising"]["is_set"]
            fs = str(rest[key]["dft"]["falling"]["sustain"] + 1)
            fi = rest[key]["dft"]["falling"]["is_set"]
            
            results.append([name, rr, rc, rs, ri, fr, fc, fs, fi])
        logger.info("Mgt Routes: %s" % results)
        return results
    
    #actual values,(if wc is none,else dft)
    def parseTunnelsTCARest(self, rest,tunnelname):
        results = []
        for key in list(rest.keys()):
            name = rest[key]['UI']['descr'][7:]
            units = rest[key]['UI']['units']
            if 'wc' in rest[key] and tunnelname in rest[key]['wc']:
                if "%" in units:
                    if "tenth %" in units:
                        rr = str(int(rest[key]['wc'][tunnelname]['rising']['raiseVal'])/10) + "%"
                        rc = str(int(rest[key]['wc'][tunnelname]['rising']['clearVal'])/10) + "%"
                        fr = str(int(rest[key]["wc"][tunnelname]["falling"]["raiseVal"])/10) + "%"
                        fc = str(int(rest[key]["wc"][tunnelname]["falling"]["clearVal"])/10) + "%"
                    
                    else:
                        rr = str(rest[key]['wc'][tunnelname]['rising']['raiseVal']) + "%"
                        rc = str(rest[key]['wc'][tunnelname]['rising']['clearVal']) + "%"
                        fr = str(rest[key]["wc"][tunnelname]["falling"]["raiseVal"]) + "%"
                        fc = str(rest[key]["wc"][tunnelname]["falling"]["clearVal"]) + "%"
                else:
                    rr = str(rest[key]['wc'][tunnelname]['rising']['raiseVal']) + " " + rest[key]['UI']['units']
                    rc = str(rest[key]['wc'][tunnelname]['rising']['clearVal']) + " " + rest[key]['UI']['units']
                    fr = str(rest[key]["wc"][tunnelname]["falling"]["raiseVal"]) + " " + rest[key]['UI']['units']
                    fc = str(rest[key]["wc"][tunnelname]["falling"]["clearVal"]) + " " + rest[key]['UI']['units']
                    
                rs = str(rest[key]["wc"][tunnelname]["rising"]["sustain"] + 1)
                ri = rest[key]["wc"][tunnelname]["rising"]["is_set"]
                fs = str(rest[key]["wc"][tunnelname]["falling"]["sustain"] + 1)
                fi = rest[key]["wc"][tunnelname]["falling"]["is_set"]
                
            else:
                if "%" in units:
                    if "tenth %" in units:
                        rr = str(int(rest[key]['dft']['rising']['raiseVal'])/10) + "%"
                        rc = str(int(rest[key]['dft']['rising']['clearVal'])/10) + "%"
                        fr = str(int(rest[key]["dft"]["falling"]["raiseVal"])/10) + "%"
                        fc = str(int(rest[key]["dft"]["falling"]["clearVal"])/10) + "%"
                    
                    else:
                        rr = str(rest[key]['dft']['rising']['raiseVal']) + "%"
                        rc = str(rest[key]['dft']['rising']['clearVal']) + "%"
                        fr = str(rest[key]["dft"]["falling"]["raiseVal"]) + "%"
                        fc = str(rest[key]["dft"]["falling"]["clearVal"]) + "%"
                else:
                    rr = str(rest[key]['dft']['rising']['raiseVal']) + " " + rest[key]['UI']['units']
                    rc = str(rest[key]['dft']['rising']['clearVal']) + " " + rest[key]['UI']['units']
                    fr = str(rest[key]["dft"]["falling"]["raiseVal"]) + " " + rest[key]['UI']['units']
                    fc = str(rest[key]["dft"]["falling"]["clearVal"]) + " " + rest[key]['UI']['units']
                
                rs = str(rest[key]["dft"]["rising"]["sustain"] + 1)
                ri = rest[key]["dft"]["rising"]["is_set"]
                fs = str(rest[key]["dft"]["falling"]["sustain"] + 1)
                fi = rest[key]["dft"]["falling"]["is_set"]
            
            results.append([name, rr, rc, rs, ri, fr, fc, fs, fi])
        logger.info("Mgt Routes: %s" % results)
        return results
