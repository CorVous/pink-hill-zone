var m=GameObject.Find("Warp threads").GetComponent<MeshFilter>().sharedMesh; var u1=new List<Vector2>(); m.GetUVs(1,u1);
for(int i=0;i<u1.Count;i++) u1[i]=new Vector2(u1[i].x,(i%8)/7f); m.SetUVs(1,u1); EditorUtility.SetDirty(m); AssetDatabase.SaveAssets(); return "uv1 "+u1.Count;
