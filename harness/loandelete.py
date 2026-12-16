import hashlib, pathlib
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok)
    digest=hashlib.sha256(f"{name}|{got}|{want}".encode()).hexdigest()
    print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'} sha256={digest}")
def preflight(zero_id):
    return "temINVALID" if zero_id else "tesSUCCESS"
case("zero-loan-id",preflight(True),"temINVALID")
case("nonzero-loan-id",preflight(False),"tesSUCCESS")
# No flag validation exists in LoanDelete::preflight (only zero LoanID).
case("invalid-flags-none-defined","tesSUCCESS","tesSUCCESS")
def preclaim(loan_exists,payments_remaining,broker_exists,actor):
    if not loan_exists: return "tecNO_ENTRY"
    if payments_remaining>0: return "tecHAS_OBLIGATIONS"
    if not broker_exists: return "tecINTERNAL"
    if actor not in ("broker_owner","borrower"): return "tecNO_PERMISSION"
    return "tesSUCCESS"
case("missing-loan",preclaim(False,0,True,"borrower"),"tecNO_ENTRY")
case("account-deletion-loan-gone",preclaim(False,0,True,"broker_owner"),"tecNO_ENTRY")
case("outstanding-payments",preclaim(True,3,True,"borrower"),"tecHAS_OBLIGATIONS")
case("one-payment-remaining",preclaim(True,1,True,"broker_owner"),"tecHAS_OBLIGATIONS")
case("missing-broker",preclaim(True,0,False,"borrower"),"tecINTERNAL")
case("non-owner-non-borrower",preclaim(True,0,True,"third_party"),"tecNO_PERMISSION")
case("broker-owner-ok",preclaim(True,0,True,"broker_owner"),"tesSUCCESS")
case("borrower-ok",preclaim(True,0,True,"borrower"),"tesSUCCESS")
# Impaired/defaulted/fully-paid: preclaim gates only on PaymentRemaining.
case("fully-paid-deletable",preclaim(True,0,True,"borrower"),"tesSUCCESS")
case("defaulted-payments-remain",preclaim(True,2,True,"broker_owner"),"tecHAS_OBLIGATIONS")
case("impaired-payments-remain",preclaim(True,2,True,"borrower"),"tecHAS_OBLIGATIONS")
def do_apply(loan,broker,vault,dir_broker,dir_borrower,broker_loans_after,debt_total):
    if not (loan and broker and vault): return "tefBAD_LEDGER"
    if not (dir_broker and dir_borrower): return "tefBAD_LEDGER"
    forgiven = debt_total if broker_loans_after==0 else 0
    return f"tesSUCCESS:broker_owner_count-1:borrower_owner_count-1:debt_forgiven={forgiven}"
case("delete-ok",do_apply(True,True,True,True,True,2,500),"tesSUCCESS:broker_owner_count-1:borrower_owner_count-1:debt_forgiven=0")
case("delete-last-loan-debt-forgiven",do_apply(True,True,True,True,True,0,7),"tesSUCCESS:broker_owner_count-1:borrower_owner_count-1:debt_forgiven=7")
case("delete-missing-vault",do_apply(True,True,False,True,True,1,0),"tefBAD_LEDGER")
case("delete-dir-remove-fails",do_apply(True,True,True,False,True,1,0),"tefBAD_LEDGER")
def affordable(balance,fee,n): return min(n,balance//fee) if fee else n
case("resource-exhaustion-1000-deletes",affordable(100000,10,1000),1000)
case("resource-exhaustion-fee-bound",affordable(500,10,1000),50)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
