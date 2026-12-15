import { useState, useEffect } from 'react';
import { getFallbackSVG } from '../data/menuData';

export function MenuItemImage({ item, className = '' }) {
  const fallbackSrc = getFallbackSVG(item.name, item.category);
  const [src, setSrc] = useState(item.img || fallbackSrc);

  useEffect(() => {
    setSrc(item.img || fallbackSrc);
  }, [item.img, fallbackSrc]);

  return (
    <img
      src={src}
      alt={item.name}
      loading="lazy"
      className={className}
      onError={() => {
        if (src !== fallbackSrc) {
          setSrc(fallbackSrc);
        }
      }}
    />
  );
}
