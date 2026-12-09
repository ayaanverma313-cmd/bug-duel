import os
import streamlit as st
from claude_client import ask, read_json
from duel import SAMPLE, CHALLENGER, duel

st.set_page_config(page_title="Bug Duel",layout="wide")
st.title("Bug Duel")
st.write("Two C++ solutions. One small input that makes their outputs disagree.")
st.caption("Input contract: n, followed by n signed integers. The bundled pair tries to find the maximum.")
a,b=st.columns(2)
left=a.text_area("Reference C++17",SAMPLE,height=250)
right=b.text_area("Challenger C++17",CHALLENGER,height=250)
ai=st.checkbox("Send these programs to Claude for extra integer-array cases")
native=False
if os.getenv("BUG_DUEL_TRUSTED_LOCAL")=="1":
    native=st.checkbox("Run my trusted C++ directly on this machine")
if st.button("Find a counterexample",type="primary"):
    try:
        cases=[]
        if ai:
            cases=read_json(ask("Suggest up to 8 integer arrays for differential testing. Return only JSON list of lists, lengths 1–20, entries between -10000 and 10000. Programs:\n"+left+"\n"+right))
            if not isinstance(cases,list) or len(cases)>8 or not all(isinstance(a,list) and 1<=len(a)<=20 and all(type(x)==int and abs(x)<=10000 for x in a) for a in cases):
                raise ValueError("Unexpected Claude case format.")
        with st.spinner("Compiling and comparing…"):
            report=duel(left,right,native,cases)
        if "reduced" in report:
            st.subheader("Reduced failing input")
            st.code(str(len(report["reduced"]))+"\n"+" ".join(map(str,report["reduced"])))
            a,b=st.columns(2)
            a.metric("Reference",report["outputs"][0])
            b.metric("Challenger",report["outputs"][1])
        st.json(report)
    except Exception as error:
        st.error(str(error))

