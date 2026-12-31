def tone(x):
 x=x*np.array([.95,.994,1.075])
 x=x*.33
 lum=np.sum(x*np.array([.24,.66,.1]),axis=2,keepdims=True)
 x=lum+(x-lum)*.88
 x=np.maximum(0,x)
 y=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14)
 return (np.clip(y,0,1)**(1/2.2)*255+.5).astype('uint8')
out=Image.fromarray(tone(im))
out.filter(ImageFilter.UnsharpMask(radius=1.2,percent=68,threshold=2)).save(output,quality=96)
